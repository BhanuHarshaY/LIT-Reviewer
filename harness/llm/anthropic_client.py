"""Anthropic client: the same request settings as the baseline agent.

Sent: model, max_tokens (AGENT_MAX_TOKENS, as in the baseline), system,
messages, and top-level auto prompt caching (cost only, as in the baseline).
With a schema, output_config.format carries the SDK's transform_schema() of the
Pydantic model (it keeps $defs and moves unsupported constraints into
descriptions), and the reply is validated against the full model. This is
what messages.parse() does, but parse() can't take cache_control, which the
baseline sends; messages.create() is used for both cases.

Never sent: temperature, top_p, top_k (the API rejects sampling parameters),
thinking or effort (OD7: API defaults; adaptive thinking and effort high on
Sonnet 5.5), tool_choice, fallbacks. There is no thinking_level for this
provider. By default the SDK's own retries are off (max_retries=0) so that
every retry goes through RetryPolicy and is reported.

The one exception (OD7 as amended 12 and 13 Dec): screener_effort maps a
screener (A, B or C) to an effort level, sent as output_config.effort on that
screener's calls to the screen node only. make_client sets it for the proposed
agent from screen_effort in config/models.yaml. A screener it leaves out (A
since 13 Dec) keeps the API default, and so does resolve, which reuses the
screener code under its own node. The effort is added after the check for
forbidden fields, which still covers everything else in the request.

Two options let an existing caller keep its exact requests: cache=False
leaves out cache_control, and sdk_max_retries keeps the SDK's retries (the
simulated user uses both, so its requests match the stored baseline runs).

cache="prefix" (the proposed agent's nodes, DESIGN.md §9) puts one breakpoint
after the fixed part of the request instead of top-level auto caching, which
writes the whole prompt every call: a user message that carries
``cache_prefix_chars`` is sent as two text blocks, the first (its fixed part:
the criteria) marked ``cache_control``; with no such message, the system prompt
is marked. The marker key never reaches the API. A prefix under the model's
minimum (512 tokens on Sonnet 5.5) silently isn't cached.
"""
from __future__ import annotations

import anthropic

from ..config import AGENT_MAX_TOKENS, EFFORT_LEVELS, EFFORT_NODES, SCREENERS
from .base import (
    LLMClient, Reply, RetryableError, Usage, check_no_forbidden_fields,
)

# 429 rate limit, 529 overloaded, 503 unavailable: worth waiting for. Connection errors and timeouts
# (APIConnectionError, which includes APITimeoutError) are retried too.
RETRYABLE_STATUS = {429, 503, 529}
EPHEMERAL = {"type": "ephemeral"}


class AnthropicClient(LLMClient):
    provider = "anthropic"

    def __init__(self, model: str, max_tokens: int = AGENT_MAX_TOKENS, client=None, cache: bool | str = True,
                 sdk_max_retries: int = 0, screener_effort: dict[str, str] | None = None, **kw):
        if "thinking_level" in kw:
            raise TypeError("thinking_level is never applied to anthropic")
        bad = {w: e for w, e in (screener_effort or {}).items() if w not in SCREENERS or e not in EFFORT_LEVELS}
        if bad:
            raise ValueError(f"screener_effort takes screeners {SCREENERS} and levels {EFFORT_LEVELS}, got {bad}")
        super().__init__(model, max_tokens, **kw)
        self.cache = cache
        self.screener_effort = dict(screener_effort or {})
        self.client = client or anthropic.Anthropic(max_retries=sdk_max_retries)

    def request(self, system: str, messages: list[dict], schema=None, node: str | None = None,
                screener: str | None = None) -> dict:
        msgs = [{"role": m["role"], "content": m["content"]} for m in messages]    # no marker keys to the API
        req = dict(
            model=self.model,
            max_tokens=self.max_tokens,
            system=system,
            messages=msgs,
        )
        if self.cache == "prefix":
            at = next((i for i, m in enumerate(messages) if m.get("cache_prefix_chars")), None)
            if at is None:
                req["system"] = [{"type": "text", "text": system, "cache_control": EPHEMERAL}]
            else:
                text, n = messages[at]["content"], messages[at]["cache_prefix_chars"]
                blocks = [{"type": "text", "text": text[:n], "cache_control": EPHEMERAL}]
                if text[n:]:
                    blocks.append({"type": "text", "text": text[n:]})
                msgs[at] = {"role": messages[at]["role"], "content": blocks}
        elif self.cache:
            req["cache_control"] = dict(EPHEMERAL)
        if schema is not None:
            req["output_config"] = {"format": {"type": "json_schema",
                                               "schema": anthropic.transform_schema(schema)}}
        check_no_forbidden_fields(req)
        if node in EFFORT_NODES and screener in self.screener_effort:   # the one sanctioned setting, after the
            req["output_config"] = {**req.get("output_config", {}),       # check (OD7, 12 and 13 Dec)
                                    "effort": self.screener_effort[screener]}
        return req

    def _call(self, node, system, messages, schema, screener=None):
        req = self.request(system, messages, schema, node=node, screener=screener)
        try:
            response = self.client.messages.create(**req)
        except anthropic.APIStatusError as e:
            if e.status_code in RETRYABLE_STATUS:
                raise RetryableError(f"anthropic {e.status_code}: {e.message}",
                                     retry_after=_retry_after(e)) from e
            raise
        except anthropic.APIConnectionError as e:     # network failures and timeouts (APITimeoutError)
            raise RetryableError(f"anthropic connection error: {type(e).__name__}: {e}") from e
        blocks = [b.text for b in response.content if b.type == "text"]
        stop = {"refusal": "refusal", "max_tokens": "max_tokens"}.get(response.stop_reason, "ok")
        u = response.usage
        usage = Usage(
            provider=self.provider, model=self.model,
            input_tokens=u.input_tokens or 0, output_tokens=u.output_tokens or 0,
            cache_read_input_tokens=getattr(u, "cache_read_input_tokens", 0) or 0,
            cache_creation_input_tokens=getattr(u, "cache_creation_input_tokens", 0) or 0,
        )
        return Reply(text="".join(blocks), usage=usage, stop_reason=response.stop_reason, stop=stop,
                     blocks=blocks, raw=response)


def _retry_after(e) -> float | None:
    try:
        return float(e.response.headers.get("retry-after"))
    except (AttributeError, TypeError, ValueError):
        return None
