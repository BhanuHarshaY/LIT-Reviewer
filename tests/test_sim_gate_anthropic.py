"""The sim user's gate answer on anthropic (no API schema; the reply text parsed with SimGateAnswer) and the
api_error fallback. Claude's structured output rejects SimGateAnswer's edit union with a 400 ("The compiled
grammar is too large"), found by the Claude smoke test before calibration. Since 12 Dec only a temporary error
(connection, timeout, 408, 429, 5xx) is answered by the fallback; any other API error reaches the agent.

No network: the clients are fakes that report a provider.
"""
import copy
import json
import tempfile
import unittest
from unittest import mock

import anthropic
import httpx

from harness import run
from harness.config import load_models, resolve_models
from harness.cost_guard import CostLimitReached
from harness.llm import FakeClient, RetryableError
from harness.metrics.extra import gate_metrics
from harness.recorder import Recorder
from harness.users import sim_user
from harness.users.sim_user import SimUser, temporary_api_error

from tests.test_sim_gate import APPROVE, CASE, PLAN, events

EDIT = {"action": "edit", "edits": [{"op": "remove_query", "target": "Q2", "value": None}], "note": ""}


class ProviderFake(FakeClient):
    def __init__(self, provider, **kw):
        super().__init__(sleep=lambda s: None, **kw)
        self.provider = provider


def status_error(cls, code, message="error"):
    req = httpx.Request("POST", "https://api.anthropic.com/v1/messages")
    return cls(message, response=httpx.Response(code, request=req), body=None)


def bad_request():
    return status_error(anthropic.BadRequestError, 400,
                        "The compiled grammar is too large, which would cause performance issues.")


def overloaded():
    return status_error(anthropic.OverloadedError, 529, "Overloaded")


def gemini_error(cls, code):
    return cls(code, {"error": {"code": code, "message": "error", "status": "STATUS"}})


class TestGateAnswerOnAnthropic(unittest.TestCase):
    def user(self, fixtures, provider="anthropic", client=None):
        rec = Recorder(tempfile.mkdtemp())
        client = client or ProviderFake(provider, fixtures={"sim_gate": fixtures, "sim_user": "/done"})
        u = SimUser(CASE, "You are a PhD student.", {}, "fake", rec, 6, client=client)
        u.next_message(None)
        return u, client, rec

    def test_no_schema_on_anthropic_and_the_text_is_parsed(self):
        reply = "```json\n" + json.dumps(EDIT) + "\n```"                       # fenced, as models sometimes do
        u, client, rec = self.user(reply)
        resp = u.answer_gate(PLAN)
        self.assertIsNone(client.calls[0]["schema"])
        self.assertEqual((resp.action, [e.target for e in resp.edits]), ("edit", ["Q2"]))
        self.assertEqual(events(rec, "sim_gate_fallback"), [])

    def test_gemini_and_fake_keep_the_schema(self):
        for provider in ("gemini", "fake"):
            with self.subTest(provider=provider):
                u, client, _ = self.user(APPROVE, provider=provider)
                u.answer_gate(PLAN)
                self.assertEqual(client.calls[0]["schema"], "SimGateAnswer")

    def test_a_reply_that_doesnt_parse_gets_the_retry(self):
        u, client, rec = self.user(["I approve the plan.", json.dumps(APPROVE)])
        resp = u.answer_gate(PLAN)
        self.assertEqual(len(client.calls), 2)
        self.assertIn("isn't a gate answer in the reply format", client.calls[1]["messages"][-1]["content"])
        self.assertEqual(resp.action, "approve")
        self.assertEqual(events(rec, "sim_gate_fallback"), [])

    def test_twice_unparsable_is_the_invalid_fallback(self):
        u, client, rec = self.user(["not json", '{"action": "approve", "edits": [], "extra": 1}'])
        resp = u.answer_gate(PLAN)
        self.assertEqual(len(client.calls), 2)
        (fb,) = events(rec, "sim_gate_fallback")
        self.assertEqual((fb["reason"], fb["attempts"], resp.action), ("invalid", 2, "approve"))

    def test_the_parsed_answer_still_goes_through_the_structural_checks(self):
        bad = {"action": "edit", "edits": [{"op": "remove_query", "target": "Q9", "value": None}], "note": ""}
        u, client, rec = self.user([json.dumps(bad), json.dumps(bad)])
        u.answer_gate(PLAN)
        self.assertEqual(len(client.calls), 2)
        (fb,) = events(rec, "sim_gate_fallback")
        self.assertEqual(fb["reason"], "invalid")


class TestApiErrorFallback(unittest.TestCase):
    def raising(self, exc, provider="anthropic"):
        client = ProviderFake(provider, fixtures={"sim_user": "/done"})
        client.complete = mock.Mock(side_effect=exc)
        rec = Recorder(tempfile.mkdtemp())
        u = SimUser(CASE, "You are a PhD student.", {}, "fake", rec, 6, client=client)
        u.next_message(None)
        return u, client, rec

    def test_a_temporary_error_becomes_a_visible_fallback(self):
        u, client, rec = self.raising(overloaded())
        resp = u.answer_gate(PLAN)
        self.assertEqual((resp.action, resp.gate_id), ("approve", PLAN.gate_id))
        self.assertEqual(client.complete.call_count, 1)                       # no retry on top of the policy
        (fb,) = events(rec, "sim_gate_fallback")
        self.assertEqual((fb["reason"], fb["attempts"]), ("api_error", 1))
        self.assertIn("OverloadedError", fb["errors"][0])

    def test_retries_used_up_connection_errors_and_5xx_too(self):
        req = httpx.Request("POST", "https://api.anthropic.com")
        for exc in (RetryableError("anthropic 529: overloaded"), anthropic.APIConnectionError(request=req),
                    anthropic.APITimeoutError(request=req), status_error(anthropic.RateLimitError, 429),
                    status_error(anthropic.InternalServerError, 500),
                    status_error(anthropic.ServiceUnavailableError, 503)):
            with self.subTest(exc=type(exc).__name__):
                u, _, rec = self.raising(exc)
                self.assertEqual(u.answer_gate(PLAN).action, "approve")
                self.assertEqual(events(rec, "sim_gate_fallback")[0]["reason"], "api_error")

    def test_a_4xx_fails_loudly_instead_of_approving(self):
        """The 11 Dec review of 113037c: a 400 (or 401, 404, 422) means the request or the setup is wrong; an
        automatic approve would hide it, as the "compiled grammar is too large" 400 would have been hidden."""
        for exc in (bad_request(), status_error(anthropic.AuthenticationError, 401),
                    status_error(anthropic.NotFoundError, 404), status_error(anthropic.UnprocessableEntityError, 422)):
            with self.subTest(exc=type(exc).__name__):
                u, client, rec = self.raising(exc)
                with self.assertRaises(type(exc)):
                    u.answer_gate(PLAN)
                self.assertEqual(client.complete.call_count, 1)
                self.assertEqual(events(rec, "sim_gate_fallback"), [])

    def test_gemini_errors_are_sorted_the_same_way(self):
        from google.genai import errors as genai_errors
        for exc, temporary in ((gemini_error(genai_errors.ClientError, 429), True),
                               (gemini_error(genai_errors.ServerError, 503), True),
                               (gemini_error(genai_errors.ClientError, 400), False),
                               (gemini_error(genai_errors.ClientError, 403), False),
                               (httpx.ConnectError("connection refused"), True),
                               (ValueError("not an API error"), False)):
            with self.subTest(exc=type(exc).__name__, code=getattr(exc, "code", None)):
                self.assertIs(temporary_api_error(exc), temporary)

    def test_a_cost_stop_is_not_swallowed(self):
        u, _, rec = self.raising(CostLimitReached("limit"))
        with self.assertRaises(CostLimitReached):
            u.answer_gate(PLAN)
        self.assertEqual(events(rec, "sim_gate_fallback"), [])

    def toy_run(self, gate_error):
        """A full _toy run whose sim user gets gate_error() on every gate call; returns (result, events)."""
        models = resolve_models(dict(load_models(), provider="fake"))
        real = sim_user.sim_client

        def client(models_):
            c = real(models_)
            orig = c.complete

            def complete(node, *a, **k):
                if node == "sim_gate":
                    raise gate_error()
                return orig(node, *a, **k)
            c.complete = complete
            return c
        with mock.patch.object(run, "RUNS_DIR", __import__("pathlib").Path(tempfile.mkdtemp())), \
                mock.patch.object(run, "sim_client", client):
            result = run.run_session("_toy", "sim", "proposed", models=models, score=False)
        return result, json.loads((result.run_dir / "trajectory.json").read_text())

    def test_the_agents_turn_goes_on(self):
        """A temporary error (529 overloaded) on every gate call: the gates are approved by the fallback, the
        agent's turns end normally (no agent_error), and gate_fallbacks counts every one."""
        result, evs = self.toy_run(overloaded)
        self.assertTrue(result.ok)
        fb = [e for e in evs if e["type"] == "sim_gate_fallback"]
        self.assertTrue(fb and all(e["reason"] == "api_error" for e in fb))
        self.assertEqual(len(fb), sum(e["type"] == "gate_response" for e in evs))
        self.assertFalse([e for e in evs if e["type"] in ("agent_error", "error")])
        self.assertEqual(gate_metrics(evs)["gate_fallbacks"], len(fb))

    def test_a_400_on_every_gate_is_an_agent_error_not_an_approval(self):
        result, evs = self.toy_run(bad_request)
        self.assertEqual([e for e in evs if e["type"] == "sim_gate_fallback"], [])
        errors = [e for e in evs if e["type"] == "agent_error"]
        self.assertTrue(errors and all(e["error_type"] == "BadRequestError" for e in errors))
        self.assertEqual(gate_metrics(evs)["gate_fallbacks"], 0)


if __name__ == "__main__":
    unittest.main()
