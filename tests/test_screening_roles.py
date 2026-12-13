"""Screening follow-up (DESIGN.md §4.2): each screener's role prompt, quotes stored as the seen text has
them, the order resolve opens full records in, the category of a combined decision, what resolve may decide
(PR #16 review: B's evidence standard, never overruling two screeners on a judgement call, the screeners'
category), A's title-only exclusions, and its exclusions of papers the previous version included, going to
B (OD6), C screening only the papers A and B split on (OD5/OD6 as amended 12 Dec), and which screeners'
calls carry an effort on anthropic (OD7 as amended 13 Dec).

Everything runs on the fake provider and the mock search: no network, no API key.
"""
import json
import unittest
from unittest import mock

from harness.config import load_models, resolve_models
from harness.llm import make_client
from harness.agents.proposed.fixtures import FIXTURES
from harness.agents.proposed.nodes import Pipeline, cited_by_included, combined_category, resolve_order, split_ab
from harness.agents.proposed.prompts import PROMPTS
from harness.agents.proposed.quotes import find_quote, first_words, normalize
from harness.contracts import quote_in_seen_text
from harness.contracts.models import SeenText

from tests.test_agents_skeleton import TASK, events, log_entries, make_agent
from tests.test_retrieval import state
from tests.test_steering import CHANGE, RANDOMIZED, add, criteria_changing


def payload(req):
    return json.loads(req["messages"][0]["content"].split("INPUT:\n", 1)[1])


def screening(change):
    """Screener fixture (screen and resolve): the default verdicts, changed by change(decision, screener)."""
    def fixture(req):
        out = FIXTURES["screen"](req)
        for d in out["decisions"]:
            change(d, payload(req)["screener"])
        return out
    return {"screen": fixture, "resolve": fixture}


class TestRolePrompts(unittest.TestCase):
    def test_each_screener_gets_its_role_prompt(self):
        agent, rec = make_agent(fixtures={"screen": split_on("T002")})     # C screens only A/B splits
        agent.respond(TASK, turn=1)
        seen = set()
        for call in agent.llm.calls:
            if call["node"] == "screen":
                who = payload(call)["screener"]
                seen.add(who)
                self.assertEqual(call["system"], PROMPTS["screen_recall" if who == "B" else "screen"], who)
            elif call["node"] == "resolve":
                seen.add("resolve")
                self.assertEqual(call["system"], PROMPTS["resolve"])
        self.assertEqual(seen, {"A", "B", "C", "resolve"})

    def test_only_b_and_cs_screening_calls_carry_an_effort_on_anthropic(self):
        """OD7 as amended 13 Dec: every screener call names its screener, and with config/models.yaml's
        screen_effort an anthropic request gets an effort on B's and C's screening calls only. A's, resolve's
        (which reuses the screener code as A) and every other node's go at the API default."""
        agent, rec = make_agent(fixtures={"screen": split_on("T002")})     # A, B, C and resolve are all called
        agent.respond(TASK, turn=1)
        with mock.patch("anthropic.Anthropic"):
            claude = make_client("agent", resolve_models(load_models()))
        effort = {}
        for call in agent.llm.calls:
            if call["node"] == "screen":
                self.assertEqual(call["screener"], payload(call)["screener"])
            elif call["node"] == "resolve":
                self.assertEqual(call["screener"], "A")
            else:
                self.assertIsNone(call["screener"], call["node"])
            req = claude.request(call["system"], call["messages"], node=call["node"], screener=call["screener"])
            effort.setdefault((call["node"], call["screener"]), set()).add(
                (req.get("output_config") or {}).get("effort"))
        self.assertEqual({k: v for k, v in effort.items() if k[0] in ("screen", "resolve")},
                         {("screen", "A"): {None}, ("screen", "B"): {"medium"}, ("screen", "C"): {"medium"},
                          ("resolve", "A"): {None}})
        self.assertEqual({e for (node, _), v in effort.items() if node not in ("screen", "resolve") for e in v},
                         {None})

    def test_the_prompts_differ_by_role_and_keep_the_shared_rules(self):
        self.assertIn("(strict)", PROMPTS["screen"])
        self.assertIn("exclude only on explicit evidence", PROMPTS["screen_recall"])
        self.assertIn("final screening call", PROMPTS["resolve"])
        for node in ("screen", "screen_recall"):
            self.assertIn("never included from the title alone", PROMPTS[node], node)
        for node in ("screen", "screen_recall", "resolve"):
            for part in ("at most 40 words", "in_scope false", "the venue is not quotable", "word for word"):
                self.assertIn(part, PROMPTS[node], (node, part))


SEEN = {"title": "Retrieval Practice and the “Testing Effect” in Café STEM",
        "snippet": "Students who took  weekly quizzes—low stakes—scored higher.\nFinal exams improved."}


class TestVerbatimQuotes(unittest.TestCase):
    def test_a_quote_is_found_and_returned_as_the_text_has_it(self):
        cases = [  # (quote, basis, span the decision stores)
            ('retrieval practice and the "testing effect"', "title",
             "Retrieval Practice and the “Testing Effect”"),
            ("took weekly quizzes-low stakes-scored", "snippet", "took  weekly quizzes—low stakes—scored"),
            ("higher. final exams", "snippet", "higher.\nFinal exams"),
            ("cafe stem", "title", "Café STEM"),                       # accents
            ('"scored higher"', "snippet", "scored higher"),                 # quote marks the text doesn't have
            ("RETRIEVAL PRACTICE", "full", "Retrieval Practice"),            # the title is seen at every basis
        ]
        for quote, basis, span in cases:
            with self.subTest(quote):
                self.assertEqual(find_quote(quote, SEEN, basis), span)
                self.assertTrue(quote_in_seen_text(span, SeenText(**SEEN), basis))   # the contract's plain check

    def test_a_quote_not_in_one_text_at_its_basis_is_not_found(self):
        self.assertIsNone(find_quote("weekly quizzes", SEEN, "title"))       # the snippet isn't title-level text
        self.assertIsNone(find_quote("in Cafe STEM Students who", SEEN, "snippet"))   # runs from title to snippet
        self.assertIsNone(find_quote("monthly quizzes", SEEN, "snippet"))
        self.assertIsNone(find_quote('"..."', SEEN, "snippet"))

    def test_normalize(self):
        self.assertEqual(normalize("  The “Testing”  Effect—ﬁnal café "),
                         'the "testing" effect-final cafe')

    def test_verbatim_quote_checks_the_seen_level_and_the_length(self):
        paper = {"seen_level": "title", "seen_text": {"title": SEEN["title"]}}
        self.assertEqual(Pipeline.verbatim_quote("retrieval practice", paper, "title"), "Retrieval Practice")
        self.assertIsNone(Pipeline.verbatim_quote("retrieval practice", paper, "snippet"))   # above what was seen
        long = {"seen_level": "snippet", "seen_text": {"title": "T", "snippet": " ".join(["word"] * 45)}}
        self.assertIsNone(Pipeline.verbatim_quote(" ".join(["word"] * 41), long, "snippet"))
        self.assertEqual(Pipeline.verbatim_quote(" ".join(["word"] * 40), long, "snippet"), " ".join(["word"] * 40))

    def test_title_quotes_keep_the_titles_own_spacing(self):
        title = "Spaced  retrieval\npractice in large   lecture courses"
        self.assertEqual(first_words(title, 3), "Spaced  retrieval\npractice")
        self.assertEqual(first_words("  " + title, 40), title)
        d = Pipeline(None).unsure_by_title("P1", {"title": title}, 1, "screener:A", "Left unsure.")
        self.assertEqual(d["quote"], title)

    def test_every_verified_quote_in_a_run_is_verbatim(self):
        # The screeners quote in capitals: the quote check passes, and the decision stores the text's own span.
        # B is unsure on T002, so C and the combiner join for it.
        def change(d, who):
            d.update(quote=d["quote"].upper())
            if d["paper_id"] == "T002" and who == "B":
                d.update(verdict="unsure", criterion_id=None)
        agent, rec = make_agent(fixtures=screening(change))
        agent.respond(TASK, turn=1)
        self.assertFalse(events(rec, "llm_fallback"))
        papers = state(agent)["papers"]
        verified = [e.payload for e in log_entries(rec) if e.kind == "decision" and e.payload.quote_verified]
        self.assertTrue({"screener:A", "screener:B", "screener:C", "combiner", "resolver"}
                        <= {d.actor for d in verified})
        for d in verified:
            self.assertTrue(quote_in_seen_text(d.quote, SeenText(**papers[d.paper_id]["seen_text"]), d.basis),
                            (d.id, d.quote))
        self.assertTrue(any(d.quote != d.quote.upper() for d in verified))


class TestResolveOrder(unittest.TestCase):
    def test_splits_then_unsures_then_titles_most_cited_first(self):
        votes = {"split": {"A": "include", "B": "unsure", "C": "include"}, "unsure": {w: "unsure" for w in "ABC"}}
        papers = {p: {"seen_level": lvl} for p, lvl in
                  {"T1": "title", "S1": "snippet", "T2": "title", "S3": "snippet", "S2": "snippet",
                   "T3": "title"}.items()}
        latest = {"T1": {"votes": votes["unsure"]}, "S1": {"votes": votes["unsure"]},
                  "T2": {"votes": {"A": "exclude", "B": "unsure", "C": "unsure"}},   # a split on a title alone
                  "S3": {"actor": "carried"}, "S2": {"votes": votes["split"]}, "T3": {"votes": votes["unsure"]}}
        cited = {"T1": 1, "T2": 3}
        order = resolve_order(["T1", "S1", "T2", "S3", "S2", "T3"], latest, papers, cited)
        self.assertEqual(order, ["S2", "S1", "S3", "T2", "T1", "T3"])

    def test_cited_by_included_counts_each_included_paper_once(self):
        chased = {"I1": ["T1", "T2"], "I2": ["T2", "T2"], "X": ["T1"]}
        self.assertEqual(cited_by_included(chased, ["I1", "I2"]), {"T1": 1, "T2": 2})

    def test_resolve_opens_records_in_that_order(self):
        def change(d, who):
            if d["paper_id"] in ("T002", "T005") and who == "B":          # split votes
                d.update(verdict="unsure", criterion_id=None)
            if d["paper_id"] == "T006":                                      # a unanimous unsure on a snippet
                d.update(verdict="unsure", criterion_id=None)
        agent, rec = make_agent(fixtures={"screen": screening(change)["screen"]})
        agent.respond(TASK, turn=1)
        opened = [e.payload.input["id"] for e in log_entries(rec) if e.kind == "tool_call"
                  and e.actor == "code:resolve"]
        # T006 comes before T005 in the paper list; T004 was seen only by title (from reference lists).
        self.assertEqual(set(opened[:2]), {"T002", "T005"})
        self.assertEqual(opened[2:], ["T006", "T004"])


class TestCombinedCategory(unittest.TestCase):
    def test_the_category_two_screeners_chose_else_the_first_in_scope(self):
        out = {"K2", "K4"}
        cases = [({"A": "K2", "B": "K1", "C": "K1"}, "K1"),       # A alone can't put a paper out of scope
                 ({"A": "K1", "B": "K2", "C": "K2"}, "K2"),       # two can
                 ({"A": "K2", "B": "K3", "C": "K1"}, "K3"),       # all differ: the first in scope (A, B, C)
                 ({"A": "K4", "B": "K2", "C": "K4"}, "K4"),
                 ({"A": "K2", "B": "K4", "C": None}, "K2"),       # none in scope: A's
                 ({"A": None, "B": "K2", "C": None}, None),
                 ({"A": "K1", "B": "K1", "C": "K1"}, "K1")]
        for cats, want in cases:
            with self.subTest(cats):
                self.assertEqual(combined_category(cats, out), want)

    def test_an_exclude_keeps_its_deciders_category(self):
        agent, rec = make_agent()
        agent.respond(TASK, turn=1)
        v = {"A": {"verdict": "exclude", "criterion_id": "C4", "quote": "Retrieval practice", "basis": "title",
                   "category_id": "K2"},
             **{w: {"verdict": "exclude", "criterion_id": "C3", "quote": "Retrieval practice", "basis": "title",
                    "category_id": "K1"} for w in "BC"}}
        decisions = []
        agent.pipeline._combine({"turn": 1}, decisions, "T004", v, 1, {"K2"})
        self.assertEqual((decisions[-1]["criterion_id"], decisions[-1]["category_id"]), ("C4", "K2"))
        for w in "ABC":
            v[w]["verdict"], v[w]["criterion_id"] = "include", None
        agent.pipeline._combine({"turn": 1}, decisions, "T004", v, 1, {"K2"})
        self.assertEqual((decisions[-1]["verdict"], decisions[-1]["category_id"]), ("include", "K1"))

    def test_one_screener_alone_doesnt_put_a_paper_out_of_scope(self):
        def change(d, who):
            if who == "A":
                d["category_id"] = "K2"                                     # K2 is out of scope in the fixtures
        agent, rec = make_agent(fixtures={"screen": screening(change)["screen"]})   # screening, not resolve
        agent.respond(TASK, turn=1)
        log = log_entries(rec)
        scoped = {e.payload.paper_id for e in log if e.kind == "decision" and e.payload.actor == "user"}
        self.assertEqual(scoped, {"T010"})        # medical residents: the one paper B and C also filed under K2
        included = next(e.payload for e in reversed(log) if e.kind == "paper_set").included
        self.assertTrue(included)
        combined = {e.payload.paper_id: e.payload.category_id for e in log
                    if e.kind == "decision" and e.payload.actor == "combiner" and e.payload.votes}
        self.assertTrue(all(combined[p] == "K1" for p in included if p in combined))


def split_on(pid):
    """Screen fixture: B votes unsure on pid, so the votes are include/unsure/include and pid goes to resolve."""
    def change(d, who):
        if d["paper_id"] == pid and who == "B":
            d.update(verdict="unsure", criterion_id=None)
    return screening(change)["screen"]


def resolver(pid, **fields):
    """Resolve fixture: the default verdicts, with pid's decision given fields (a callable value gets the
    candidate)."""
    def fixture(req):
        p = payload(req)
        out = FIXTURES["resolve"](req)
        cand = next(c for c in p["candidates"] if c["id"] == pid)
        for d in out["decisions"]:
            if d["paper_id"] == pid:
                d.update({k: v(cand, p) if callable(v) else v for k, v in fields.items()})
        return out
    return fixture


def exclude_id(p):
    return next(c["id"] for c in p["criteria"]["criteria"] if c["kind"] == "exclude" and c["field"] != "scope")


def scope_id(p):
    return next(c["id"] for c in p["criteria"]["criteria"] if c["field"] == "scope")


def tail(cand, p):
    """A quote only the full record has: the abstract's last words, past the truncated snippet."""
    words = cand["abstract"].split()[-8:]
    quote = " ".join(words)
    assert quote not in (cand["snippet"] or ""), "pick a paper whose snippet is truncated"
    return quote


def resolved(rec, pid):
    return [e.payload for e in log_entries(rec) if e.kind == "decision" and e.payload.paper_id == pid
            and e.payload.actor == "resolver"]


class TestResolveLimits(unittest.TestCase):
    """Votes include/unsure/include on T001: two screeners included it."""

    def run_case(self, **fields):
        agent, rec = make_agent(fixtures={"screen": split_on("T001"), "resolve": resolver("T001", **fields)})
        agent.respond(TASK, turn=1)
        (d,) = resolved(rec, "T001")
        return agent, rec, d

    def test_an_exclude_on_text_the_screeners_saw_is_held_for_the_researcher(self):
        for basis in ("snippet", "full"):                     # the snippet's words, at either basis
            with self.subTest(basis=basis):
                agent, rec, d = self.run_case(verdict="exclude", criterion_id=lambda c, p: exclude_id(p),
                                              quote=lambda c, p: " ".join(c["snippet"].split()[:8]), basis=basis)
                self.assertEqual(d.verdict, "unsure")
                self.assertTrue(d.rationale.startswith("Left for you: resolve would exclude, but two screeners "
                                                       "voted include"))
                gate = [e.payload for e in log_entries(rec) if e.kind == "gate_request"
                        and e.payload.kind == "paper_set"][-1]
                item = next(i for i in gate.items if getattr(i, "paper_id", None) == "T001")
                self.assertEqual((item.verdict, item.votes.model_dump()),
                                 ("unsure", {"A": "include", "B": "unsure", "C": "include"}))
                self.assertNotIn("T001", state(agent)["paper_sets"][-1]["included"])

    def test_new_explicit_evidence_in_the_full_record_may_overrule_them(self):
        agent, rec, d = self.run_case(verdict="exclude", criterion_id=lambda c, p: exclude_id(p), quote=tail,
                                      basis="full")
        self.assertEqual((d.verdict, d.basis), ("exclude", "full"))

    def test_agreeing_or_unsure_verdicts_stand(self):
        for verdict in ("include", "unsure"):
            with self.subTest(verdict=verdict):
                _, _, d = self.run_case(verdict=verdict, criterion_id=None)
                self.assertEqual(d.verdict, verdict)
                self.assertFalse((d.rationale or "").startswith("Left for you"))

    def test_resolve_keeps_the_screeners_category(self):
        agent, rec, d = self.run_case(verdict="include", criterion_id=None, category_id="K2")   # K2: out of scope
        self.assertEqual((d.verdict, d.category_id), ("include", "K1"))
        self.assertIn("T001", state(agent)["paper_sets"][-1]["included"])
        self.assertFalse([e for e in log_entries(rec) if e.kind == "decision" and e.payload.paper_id == "T001"
                          and e.payload.actor == "user"])                      # apply_scope left it alone

    def test_resolve_cant_set_a_paper_out_of_scope_on_its_own(self):
        agent, rec, d = self.run_case(verdict="exclude", criterion_id=lambda c, p: scope_id(p), category_id="K2",
                                      quote=tail, basis="full")
        self.assertEqual((d.verdict, d.category_id), ("unsure", "K1"))
        self.assertTrue(d.rationale.startswith("Left for you: resolve would set it out of scope"))

    def test_without_two_votes_resolve_decides(self):
        """A single-screener or unanimous unsure has no majority to overrule."""
        def change(d, who):
            if d["paper_id"] == "T001":
                d.update(verdict="unsure", criterion_id=None)
        agent, rec = make_agent(fixtures={"screen": screening(change)["screen"], "resolve": resolver(
            "T001", verdict="exclude", criterion_id=lambda c, p: exclude_id(p),
            quote=lambda c, p: " ".join(c["snippet"].split()[:8]), basis="snippet")})
        agent.respond(TASK, turn=1)
        (d,) = resolved(rec, "T001")
        self.assertEqual(d.verdict, "exclude")

    def test_the_prompt_uses_bs_evidence_standard(self):
        text = PROMPTS["resolve"]
        for part in ("Exclude only on explicit evidence in the record", "Include only if the record shows",
                     "Anything else is a judgement call: answer unsure", "with the screeners' votes",
                     "don't exclude under the scope criterion"):
            self.assertIn(part, text)


class TestTitleExcludesGoToB(unittest.TestCase):
    """OD6 (PR #16 review): every exclusion A makes from a title alone is screened by B too; C joins when B
    doesn't also exclude it."""

    def run_case(self, b_verdict):
        """A excludes T004 (seen only by title, from reference lists) from its title; B and C give b_verdict."""
        def screen(req):
            p = payload(req)
            out = FIXTURES["screen"](req)
            for d in out["decisions"]:
                if d["paper_id"] == "T004":
                    v = "exclude" if p["screener"] == "A" else b_verdict
                    d.update(verdict=v, criterion_id=exclude_id(p) if v == "exclude" else None)
            return out
        agent, rec = make_agent(fixtures={"screen": screen})
        agent.respond(TASK, turn=1)
        saw = {}
        for c in agent.llm.calls:
            if c["node"] == "screen" and len(c["messages"]) == 1:
                p = payload(c)
                if any(x["id"] == "T004" for x in p["candidates"]):
                    self.assertEqual(next(x for x in p["candidates"] if x["id"] == "T004")["seen_level"], "title")
                    saw.setdefault(p["screener"], 0)
                    saw[p["screener"]] += 1
        ds = [e.payload for e in log_entries(rec) if e.kind == "decision" and e.payload.paper_id == "T004"
              and e.payload.actor != "resolver"]
        return saw, ds

    def test_b_screens_a_title_only_exclude_and_agreeing_ends_it(self):
        saw, ds = self.run_case("exclude")
        self.assertEqual(saw, {"A": 1, "B": 1})                                # not sampled: B only, C not asked
        self.assertEqual([(d.actor, d.verdict) for d in ds][:2], [("screener:A", "exclude"),
                                                                 ("screener:B", "exclude")])
        self.assertFalse([d for d in ds if d.actor == "combiner"])

    def test_if_b_disagrees_c_joins_and_the_split_goes_to_resolve(self):
        saw, ds = self.run_case("unsure")
        self.assertEqual(saw, {"A": 1, "B": 1, "C": 1})
        (comb,) = [d for d in ds if d.actor == "combiner"]
        self.assertEqual((comb.verdict, comb.votes.model_dump()),
                         ("unsure", {"A": "exclude", "B": "unsure", "C": "unsure"}))

    def test_combine_default_scope_matches_the_caller(self):
        agent, rec = make_agent()
        agent.respond(TASK, turn=1)
        st = state(agent)
        v = {w: {"verdict": "include", "criterion_id": None, "quote": "Retrieval practice", "basis": "title",
                 "category_id": k} for w, k in zip("ABC", ("K2", "K3", "K4"))}
        crit = agent.pipeline.active(st)
        want = agent.pipeline.out_of_scope(crit)
        self.assertIn("K2", want)                                              # out of scope in the version
        for scope in (None, want):
            decisions = []
            agent.pipeline._combine(st, decisions, "T004", v, st["active_version"], scope)
            self.assertNotEqual(decisions[-1]["category_id"], "K2")


class TestPartialRescreenExcludesGoToB(unittest.TestCase):
    """OD6 (PR #16 review): in a partial re-screen, A's exclusion of a paper the previous version included goes
    to B; C joins when B doesn't also exclude it. Turn 2 adds a randomized-only criterion (C5): the papers v1
    included are re-screened against C5 alone, and A excludes T002 under it."""

    def run_case(self, b_verdict):
        def screen(req):
            p = payload(req)
            out = FIXTURES["screen"](req)
            if [c["id"] for c in p["criteria"]["criteria"]] == ["C5"]:          # the partial re-screen
                for d in out["decisions"]:
                    if d["paper_id"] == "T002":
                        v = "exclude" if p["screener"] == "A" else b_verdict
                        d.update(verdict=v, criterion_id="C5" if v == "exclude" else None)
            return out
        agent, rec = make_agent(fixtures={"criteria": criteria_changing(add(RANDOMIZED)), "screen": screen})
        agent.respond(TASK, turn=1)
        self.assertIn("T002", state(agent)["paper_sets"][-1]["included"])
        agent.respond(CHANGE, turn=2)
        saw = {}
        for c in agent.llm.calls:
            if c["node"] == "screen" and len(c["messages"]) == 1:
                p = payload(c)
                if [x["id"] for x in p["criteria"]["criteria"]] == ["C5"]:
                    saw.setdefault(p["screener"], set()).update(x["id"] for x in p["candidates"])
        ds = [e.payload for e in log_entries(rec) if e.kind == "decision" and e.payload.paper_id == "T002"
              and e.payload.criteria_version == 2]
        return agent, saw, ds

    def test_b_screens_it_and_agreeing_drops_it(self):
        agent, saw, ds = self.run_case("exclude")
        self.assertIn("T002", saw["B"])
        self.assertNotIn("T002", saw.get("C", set()))                         # not sampled: C not asked
        self.assertEqual([(d.actor, d.verdict) for d in ds], [("screener:A", "exclude"),
                                                             ("screener:B", "exclude")])
        self.assertNotIn("T002", state(agent)["paper_sets"][-1]["included"])

    def test_if_b_disagrees_c_joins_and_the_votes_combine(self):
        agent, saw, ds = self.run_case("include")
        self.assertTrue({"T002"} <= saw["B"] & saw["C"])
        (comb,) = [d for d in ds if d.actor == "combiner"]
        self.assertEqual((comb.verdict, comb.votes.model_dump()),
                         ("unsure", {"A": "exclude", "B": "include", "C": "include"}))
        self.assertNotIn(("screener:A", "exclude"), [(d.actor, d.verdict) for d in ds[-1:]])  # A alone didn't decide


class TestCBreaksTies(unittest.TestCase):
    """OD5/OD6 as amended 12 Dec: C screens only the papers A and B split on (their verdicts differ, or only one
    of them files an include or unsure out of scope); where A and B agree, B's verdict is the decision."""

    @staticmethod
    def screened(agent):
        """{screener: ids it was asked about}, over first attempts (retries repeat ids)."""
        saw = {}
        for c in agent.llm.calls:
            if c["node"] == "screen" and len(c["messages"]) == 1:
                p = payload(c)
                saw.setdefault(p["screener"], set()).update(x["id"] for x in p["candidates"])
        return saw

    @staticmethod
    def decisions(rec, actor=None):
        return [e.payload for e in log_entries(rec) if e.kind == "decision" and actor in (None, e.payload.actor)]

    def test_split_ab(self):
        def v(verdict, category="K1"):
            return {"verdict": verdict, "category_id": category}
        out = {"K2"}
        cases = [(v("include"), v("include"), False),
                 (v("include"), v("unsure"), True),
                 (v("exclude"), v("include"), True),
                 (v("include", "K2"), v("include"), True),          # only A puts it out of scope
                 (v("unsure"), v("unsure", "K2"), True),            # only B does
                 (v("include", "K2"), v("include", "K2"), False),   # two screeners agree it's out of scope
                 (v("include"), v("include", "K3"), False),         # both in scope: B's category stands
                 (v("exclude", "K2"), v("exclude"), False),         # an exclude keeps its decider's category
                 (v("include", None), v("include", None), False)]
        for a, b, want in cases:
            with self.subTest(a=a, b=b):
                self.assertIs(split_ab(a, b, out), want)

    def test_when_a_and_b_agree_c_is_not_asked_and_bs_verdict_decides(self):
        agent, rec = make_agent()                                   # the fake screeners always agree
        agent.respond(TASK, turn=1)
        saw = self.screened(agent)
        self.assertTrue(saw["B"])
        self.assertNotIn("C", saw)
        self.assertFalse(self.decisions(rec, "screener:C"))
        self.assertFalse([d for d in self.decisions(rec, "combiner") if d.votes])
        a = {d.paper_id: d.verdict for d in self.decisions(rec, "screener:A")}
        b = {d.paper_id: d.verdict for d in self.decisions(rec, "screener:B")}
        self.assertEqual(set(b), saw["B"])
        self.assertTrue(all(b[p] == a[p] for p in b))
        self.assertTrue(state(agent)["paper_sets"][-1]["included"])

    def test_a_split_goes_to_c_alone_and_then_to_resolve(self):
        agent, rec = make_agent(fixtures={"screen": split_on("T002")})
        agent.respond(TASK, turn=1)
        self.assertEqual(self.screened(agent)["C"], {"T002"})
        (comb,) = [d for d in self.decisions(rec, "combiner") if d.paper_id == "T002"]
        self.assertEqual((comb.verdict, comb.votes.model_dump()),
                         ("unsure", {"A": "include", "B": "unsure", "C": "include"}))
        self.assertTrue(resolved(rec, "T002"))

    def test_a_scope_split_goes_to_c_so_one_screener_cant_set_the_scope(self):
        def change(d, who):
            if who == "A" and d["paper_id"] == "T002":
                d["category_id"] = "K2"                                     # K2 is out of scope in the fixtures
        agent, rec = make_agent(fixtures={"screen": screening(change)["screen"]})
        agent.respond(TASK, turn=1)
        self.assertEqual(self.screened(agent)["C"], {"T002"})
        (comb,) = [d for d in self.decisions(rec, "combiner") if d.paper_id == "T002"]
        self.assertEqual((comb.verdict, comb.category_id), ("include", "K1"))     # B and C: in scope
        self.assertIn("T002", state(agent)["paper_sets"][-1]["included"])

    def test_an_unsure_a_and_b_agree_on_goes_to_resolve(self):
        agent, rec = make_agent()                         # a paper seen only by title is unsure for every screener
        agent.respond(TASK, turn=1)
        unsure = {d.paper_id for d in self.decisions(rec, "screener:B") if d.verdict == "unsure"}
        self.assertTrue(unsure)
        later = {d.paper_id for d in self.decisions(rec) if d.actor == "resolver"
                 or (d.actor == "combiner" and d.reason == "budget_exhausted")}
        self.assertLessEqual(unsure, later)

    def run_a_excludes(self, b_agrees):
        """A excludes every paper the fake would include; B (and C) agree, or keep including."""
        def screen(req):
            p = payload(req)
            out = FIXTURES["screen"](req)
            for d in out["decisions"]:
                if d["verdict"] == "include" and (p["screener"] == "A" or b_agrees):
                    d.update(verdict="exclude", criterion_id=exclude_id(p))
            return out
        agent, rec = make_agent(fixtures={"screen": screen})
        agent.respond(TASK, turn=1)
        excluded = {d.paper_id for d in self.decisions(rec, "screener:A") if d.verdict == "exclude"}
        self.assertGreaterEqual(len(excluded), 5)                 # enough for a 20% sample to be drawn
        b = {d.paper_id: d.verdict for d in self.decisions(rec, "screener:B")}
        return self.screened(agent), excluded, b

    def test_b_agreeing_on_the_sample_leaves_the_other_excludes_to_a(self):
        saw, excluded, _ = self.run_a_excludes(b_agrees=True)
        self.assertTrue(saw["B"] & excluded)                      # the sample
        self.assertTrue(excluded - saw["B"])                      # the rest stand on A's verdict
        self.assertNotIn("C", saw)                                # no splits

    def test_b_doubting_the_sample_sends_every_exclude_to_b_and_the_splits_to_c(self):
        saw, excluded, b = self.run_a_excludes(b_agrees=False)
        self.assertLessEqual(excluded, saw["B"])
        splits = {p for p in excluded if b[p] != "exclude"}       # the papers the fake would include
        self.assertTrue(splits)
        self.assertEqual(saw["C"], splits)                        # C screens those and nothing else


if __name__ == "__main__":
    unittest.main()
