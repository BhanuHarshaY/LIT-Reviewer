"""Connection errors are retried (Anthropic and Gemini clients), and the proposed agent's cache breakpoint sits
after each node's fixed prefix (DESIGN.md §9), while the sim user's and other callers' requests don't change.

No network: the SDK clients are stubs.
"""
import json
import unittest
from types import SimpleNamespace
from unittest import mock

import anthropic
import httpx
import httpx2

from harness.agents.proposed import agent as agent_module
from harness.agents.proposed.nodes import FIXED_INPUT, Pipeline
from harness.llm.anthropic_client import AnthropicClient
from harness.llm.gemini_client import GeminiClient
from harness.users.sim_user import anthropic_sim_client

from tests.test_llm import MSG, NO_SLEEP, StubMessages, StubModels, claude_reply, gemini_reply

CRIT = {"version": 2, "criteria": [{"id": "C1", "text": "Nudges in the cafeteria"}], "categories": []}


def connection_error(cls=anthropic.APIConnectionError):
    return cls(request=httpx2.Request("POST", "https://api.anthropic.com/v1/messages"))


class TestConnectionErrorsAreRetried(unittest.TestCase):
    def anthropic(self, replies, **kw):
        stub = SimpleNamespace(messages=StubMessages(replies))
        return AnthropicClient("claude-sonnet-5-5", client=stub, **NO_SLEEP, **kw), stub.messages

    def test_anthropic_connection_error_and_timeout(self):
        c, msgs = self.anthropic([connection_error(), connection_error(anthropic.APITimeoutError), claude_reply("ok")])
        r = c.complete("screen", "sys", MSG)
        self.assertEqual((r.text, r.attempts, len(msgs.requests)), ("ok", 3, 3))

    def test_anthropic_out_of_retries_raises_the_providers_error(self):
        c, _ = self.anthropic([connection_error()] * 2)
        c.retry.max_attempts = 2
        with self.assertRaises(anthropic.APIConnectionError):
            c.complete("screen", "sys", MSG)

    def test_the_sim_users_client_is_unchanged(self):
        """retry=1 attempt and the SDK's own retries: a connection error still surfaces as the SDK's error."""
        c = anthropic_sim_client("claude-sonnet-5-5")
        c.client = SimpleNamespace(messages=StubMessages([connection_error()]))
        with self.assertRaises(anthropic.APIConnectionError):
            c.complete("sim_user", "sys", MSG)

    def test_gemini_transport_errors(self):
        for exc in (httpx.ConnectError("refused"), httpx.ReadTimeout("slow"), httpx2.ConnectError("refused")):
            with self.subTest(exc=type(exc).__name__):
                stub = SimpleNamespace(models=StubModels([exc, gemini_reply("ok")]))
                c = GeminiClient("gemini-model", client=stub, **NO_SLEEP)
                r = c.complete("screen", "sys", MSG)
                self.assertEqual((r.text, r.attempts), ("ok", 2))


class TestCacheBreakpoint(unittest.TestCase):
    def batch(self, batch_id, screener, cands):
        return Pipeline.first_message({"batch_id": batch_id, "screener": screener, "criteria": CRIT,
                                       "candidates": cands})

    def test_the_fixed_part_comes_first_and_is_marked(self):
        (m,) = self.batch("t1-b01", "A", [{"id": "W1"}])
        n = m["cache_prefix_chars"]
        self.assertEqual(m["content"][:n], "INPUT:\n{\"criteria\": " + json.dumps(CRIT, sort_keys=True))
        self.assertEqual(json.loads(m["content"].split("INPUT:\n", 1)[1]),
                         {"batch_id": "t1-b01", "screener": "A", "criteria": CRIT, "candidates": [{"id": "W1"}]})
        (other,) = self.batch("t1-b02", "C", [{"id": "W9"}, {"id": "W8"}])
        self.assertEqual(other["content"][:other["cache_prefix_chars"]], m["content"][:n])   # batches share it

    def test_no_fixed_key_keeps_the_old_text(self):
        data = {"section_id": "S1", "claims": [{"id": "S1-c1"}]}
        (m,) = Pipeline.first_message(data)
        self.assertEqual(m, {"role": "user", "content": "INPUT:\n" + json.dumps(data, ensure_ascii=False,
                                                                                sort_keys=True)})
        self.assertEqual(FIXED_INPUT, ("criteria",))

    def test_prefix_mode_splits_the_message(self):
        c = AnthropicClient("claude-sonnet-5-5", client=SimpleNamespace(), cache="prefix")
        msgs = self.batch("t1-b01", "A", [{"id": "W1"}]) + [{"role": "assistant", "content": "x"},
                                                            {"role": "user", "content": "retry"}]
        req = c.request("sys", msgs)
        self.assertNotIn("cache_control", req)                              # no top-level auto caching
        self.assertEqual(req["system"], "sys")
        first = req["messages"][0]["content"]
        self.assertEqual(first[0]["cache_control"], {"type": "ephemeral"})
        self.assertNotIn("cache_control", first[1])
        self.assertEqual(first[0]["text"] + first[1]["text"], msgs[0]["content"])
        self.assertEqual(req["messages"][1:], [{"role": "assistant", "content": "x"},
                                               {"role": "user", "content": "retry"}])
        self.assertNotIn("cache_prefix_chars", json.dumps(req))

    def test_prefix_mode_without_a_fixed_part_marks_the_system_prompt(self):
        c = AnthropicClient("claude-sonnet-5-5", client=SimpleNamespace(), cache="prefix")
        req = c.request("system prompt", Pipeline.first_message({"claims": []}))
        self.assertEqual(req["system"], [{"type": "text", "text": "system prompt", "cache_control": {"type": "ephemeral"}}])
        self.assertIsInstance(req["messages"][0]["content"], str)
        self.assertNotIn("cache_control", req)

    def test_other_modes_are_unchanged_and_never_send_the_marker(self):
        msgs = self.batch("t1-b01", "A", [{"id": "W1"}])
        auto = AnthropicClient("claude-sonnet-5-5", client=SimpleNamespace()).request("sys", msgs)
        self.assertEqual(auto["cache_control"], {"type": "ephemeral"})
        self.assertEqual(auto["messages"], [{"role": "user", "content": msgs[0]["content"]}])
        off = AnthropicClient("claude-sonnet-5-5", client=SimpleNamespace(), cache=False).request("sys", MSG)
        self.assertEqual(set(off), {"model", "max_tokens", "system", "messages"})
        self.assertEqual(off["messages"], MSG)
        self.assertIs(anthropic_sim_client("claude-sonnet-5-5").cache, False)    # the sim user: no cache_control

    def test_the_proposed_agent_asks_for_prefix_caching_on_anthropic_only(self):
        from harness.tools.budgeted import BudgetedTools
        seen = {}

        def fake_make(role, models, **kw):
            seen[models["provider"]] = kw
            return SimpleNamespace(provider=models["provider"])
        tools = mock.Mock(spec=BudgetedTools)
        with mock.patch.object(agent_module, "make_client", fake_make):
            for provider in ("anthropic", "gemini", "fake"):
                agent_module.ProposedAgent({"provider": provider}, tools, mock.Mock())
        self.assertEqual(seen["anthropic"], {"cache": "prefix"})
        self.assertEqual(seen["gemini"], {})
        self.assertEqual(list(seen["fake"]), ["fixtures"])


if __name__ == "__main__":
    unittest.main()
