"""harness.survey.review_text: checks a study run folder for identifying details before it's committed (offline)."""
import codecs
import io
import json
import re
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from harness.contracts import GateResponse, chain_errors, line_sha256
from harness.contracts.log import Message
from harness.survey import review_text
from harness.survey.survey import write_interview_template

NOTE = "My advisor Dr Smith wants RCTs only."
QUERY = "Smith lab cafeteria trial"
PHONE = "Call me on +1 617 555 0101"
RESPONSE = {"gate_id": "gplan-t1-r1", "action": "edit", "responder": "human", "latency_s": 3.0, "note": NOTE,
            "edits": [
                {"op": "edit_criterion", "target": "C1", "value": {"kind": "include", "text": "RCTs only"}},
                {"op": "set_scope", "target": "K2", "value": {"in_scope": False}},
                {"op": "add_query", "target": None, "value": {"text": QUERY, "purpose": "re-search"}},
                {"op": "expect_paper", "target": None, "value": {"title": "My own 2024 paper", "year": 2024}},
            ]}


def log_text(entries, newline="\n") -> str:
    """log.jsonl as RunLog writes it: compact JSON lines, each holding the hash of the line before."""
    lines, prev = [], None
    for seq, (kind, payload, turn) in enumerate(entries, 1):
        line = json.dumps({"seq": seq, "ts": "2026-12-15T10:00:00Z", "turn": turn, "kind": kind, "actor": "user",
                           "payload": payload, "prev_sha256": prev, "usage": None},
                          separators=(",", ":"), ensure_ascii=False)
        lines.append(line)
        prev = line_sha256(line)
    return "".join(line + newline for line in lines)


def write_run(d: Path, newline="\n") -> Path:
    events = [
        {"type": "user_message", "ts": "t", "turn": 1, "source": "human", "text": "Map the field of X."},
        {"type": "agent_message", "ts": "t", "turn": 1, "text": "Here is a map, ask me at bob@example.org"},
        {"type": "gate_response", "ts": "t", "turn": 1, "gate_id": "gplan-t1-r1", "responder": "human",
         "action": "edit", "response": RESPONSE},
        {"type": "tool_call", "ts": "t", "turn": 1, "name": "search_papers", "input": {"query": QUERY}},
        {"type": "user_message", "ts": "t", "turn": 2, "source": "human", "text": PHONE},
        {"type": "agent_message", "ts": "t", "turn": 2, "text": "As Dr. Smith asked, only RCTs are kept."},
    ]
    (d / "trajectory.json").write_text(json.dumps(events, indent=2), encoding="utf-8")
    (d / "log.jsonl").write_bytes(log_text([
        ("user_message", {"text": "Map the field of X."}, 1),
        ("gate_response", RESPONSE, 1),
        ("query", {"id": "Q3", "text": QUERY, "purpose": "re-search"}, 1),
        ("user_message", {"text": PHONE}, 2),
    ], newline).encode("utf-8"))
    (d / "config.json").write_text(json.dumps({"case": "case3_field_map", "agent": "proposed"}), encoding="utf-8")
    (d / "survey.json").write_text(json.dumps({"participant_id": "P1", "likert": []}), encoding="utf-8")
    (d / "addendum.json").write_text(json.dumps({"reason": "The gates helped, see www.mylab.edu"}),
                                     encoding="utf-8")
    notes = write_interview_template(d, {"case": "case3_field_map", "agent": "proposed"}, "P1")
    notes.write_text(notes.read_text(encoding="utf-8").replace(
        "Notes:\n", 'Notes:\nFelt lost at the second card.\n### Quote: "my lab only does RCTs"\n'
                    "#2 her advisor checks every paper\n", 1), encoding="utf-8")
    return d


def run_main(*args) -> tuple[int, str]:
    out = io.StringIO()
    with redirect_stdout(out):
        code = review_text.main([str(a) for a in args])
    return code, out.getvalue()


class TestFreeText(unittest.TestCase):
    def test_lists_what_the_participant_and_interviewer_wrote(self):
        with tempfile.TemporaryDirectory() as tmp:
            items = review_text.free_text(write_run(Path(tmp)))
        texts = [i["text"] for i in items]
        self.assertEqual(texts[0], "Map the field of X.")
        self.assertIn("fixed first message", items[0]["where"])
        for typed in (NOTE, "RCTs only", QUERY, "My own 2024 paper", "P1", "The gates helped, see www.mylab.edu",
                      "- Participant ID: P1", "Felt lost at the second card.", '### Quote: "my lab only does RCTs"',
                      "#2 her advisor checks every paper"):   # notes that start with # are notes too
            self.assertIn(typed, texts)
        for code in ("include", "C1", "K2", "edit_criterion", "re-search"):    # codes, not typed text
            self.assertNotIn(code, texts)
        self.assertFalse([t for t in texts if t in ("Notes:", "- Interviewer:") or t.startswith(
            ("## ", "# Interview notes", "Questions are from"))])           # the template's own lines
        self.assertFalse(any("bob@example.org" in t for t in texts))         # the agent's words aren't listed
        self.assertEqual((texts.count(NOTE), texts.count(PHONE)), (1, 1))    # in both files, listed once

    def test_lists_every_copy_of_typed_words(self):
        with tempfile.TemporaryDirectory() as tmp:
            items = {i["text"]: i for i in review_text.free_text(write_run(Path(tmp)))}
        self.assertEqual(items[NOTE]["copies"], ["log.jsonl line 2 (gate_response)"])
        self.assertEqual(items[PHONE]["copies"], ["log.jsonl line 4 (user_message)"])
        self.assertEqual(items[QUERY]["copies"], ["trajectory.json (tool_call, turn 1)",
                                                  "log.jsonl line 2 (gate_response)", "log.jsonl line 3 (query)"])
        self.assertEqual(items["Map the field of X."]["copies"], [])          # the fixed first message

    def test_log_only_messages_are_listed(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = write_run(Path(tmp))
            events = json.loads((d / "trajectory.json").read_text(encoding="utf-8"))
            (d / "trajectory.json").write_text(json.dumps(events[:2]), encoding="utf-8")   # cut short
            items = review_text.free_text(d)
        phone = next(i for i in items if i["text"] == PHONE)
        self.assertEqual((phone["where"], phone["flags"]), ("message 2", ["phone"]))
        self.assertIn(NOTE, [i["text"] for i in items])

    def test_an_untouched_template_lists_only_the_code(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            (d / "trajectory.json").write_text("[]", encoding="utf-8")
            write_interview_template(d, {"case": "_toy", "agent": "baseline"}, "p 2")
            self.assertEqual([i["text"] for i in review_text.free_text(d)], ["- Participant ID: P2"])


class TestFlags(unittest.TestCase):
    def test_flags_contact_details(self):
        self.assertEqual(review_text.flags("write to a.b@uni.edu"), ["email"])
        self.assertEqual(review_text.flags(PHONE), ["phone"])
        self.assertEqual(review_text.flags("see https://x.org"), ["web address"])
        self.assertEqual(review_text.flags("my code is on github.com/jdoe-lab"), ["web address"])
        self.assertEqual(review_text.flags("our site is mylab.edu."), ["web address"])
        self.assertEqual(review_text.flags("617/555-0101"), ["phone"])
        self.assertEqual(review_text.flags("617\u2011555\u20110101 or (617) 555\u20130101"), ["phone"])
        self.assertEqual(review_text.flags("mail bob@example.org, call 617.555.0101"), ["email", "phone"])

    def test_no_flags_on_ordinary_text(self):
        for text in ("I kept 12 of 28 papers from 2019-2024", "I expected W2147377838 to be included",
                     "e.g. RCTs, i.e. trials; 0.83 vs. 1.2", "doi 10.1016/j.appet.2019.01.001", "Ł. Kowalski 2021"):
            self.assertEqual(review_text.flags(text), [], text)


class TestReport(unittest.TestCase):
    def test_report_and_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            run_dir = write_run(Path(tmp))
            code, text = run_main(run_dir)
            self.assertEqual(code, 0)
            self.assertEqual(review_text.main([str(Path(tmp) / "missing")]), 2)
        self.assertFalse([line for line in text.splitlines() if line.startswith("FIX")])
        self.assertIn("marked CHECK", text)
        self.assertIn(f"CHECK (phone) [chat · message 2]\n    {PHONE}\n    also in: log.jsonl line 4 (user_message)",
                      text)
        self.assertIn("CHECK (web address) [comparison question · reason]", text)

    def test_find_lists_every_place(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, text = run_main(write_run(Path(tmp)), "--find", "smith", "--find", "Jones")
        self.assertEqual(code, 0)
        self.assertIn('"smith": 5 place(s)', text)
        self.assertIn("trajectory.json (agent_message, turn 2): As Dr. Smith asked", text)   # the agent's own words
        self.assertIn("log.jsonl line 3 (query)", text)
        self.assertIn('"Jones": not found', text)

    def test_what_must_be_fixed_fails_the_check(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, text = run_main(tmp)                                  # an empty folder isn't a run
            self.assertEqual(code, 2)
            self.assertIn("FIX no trajectory.json", text)
            d = Path(tmp) / "run"
            d.mkdir()
            write_run(d)
            code, text = run_main(tmp)                                  # the run's parent, passed by mistake
            self.assertEqual(code, 2)
            self.assertIn("FIX no trajectory.json", text)
            self.assertIn("FIX run/: a folder inside the run folder", text)
            (d / "checkpoints.sqlite").write_bytes(b"SQLite format 3\0")   # gitignored: fine
            (d / "interview_notes.md").write_bytes(codecs.BOM_UTF8 + (d / "interview_notes.md").read_bytes())
            self.assertEqual(run_main(d)[0], 0)
            (d / "trajectory - Copy.json").write_text("[]", encoding="utf-8")
            code, text = run_main(d)
            self.assertEqual(code, 2)
            self.assertIn("FIX trajectory - Copy.json: not a file the run writes", text)

    def test_files_saved_badly_are_read_and_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = write_run(Path(tmp))
            (d / "trajectory.json").write_bytes(codecs.BOM_UTF8 + (d / "trajectory.json").read_bytes())
            (d / "addendum.json").write_bytes(json.dumps({"reason": "Name: 李雷"}).encode("utf-16"))
            items, problems = review_text.check(d)
            self.assertIn(PHONE, [i["text"] for i in items])
            self.assertIn("Name: 李雷", [i["text"] for i in items])
            self.assertEqual([p.split(":")[0] for p in problems], ["trajectory.json", "addendum.json"])
            self.assertIn("byte-order mark", problems[0])
            (d / "survey.json").write_text('{"participant_id": "P1",}', encoding="utf-8")   # a bad hand edit
            self.assertIn("survey.json isn't valid JSON (line 1", " ".join(review_text.check(d)[1]))

    def test_output_survives_a_cp1252_pipe(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = write_run(Path(tmp))
            (d / "addendum.json").write_text(json.dumps({"reason": "Name: 李雷"}), encoding="utf-8")
            raw = io.BytesIO()
            pipe = io.TextIOWrapper(raw, encoding="cp1252")
            with redirect_stdout(pipe):
                self.assertEqual(review_text.main([str(d)]), 0)
            pipe.flush()
        self.assertIn(b"Name: \\u674e\\u96f7", raw.getvalue())


class TestRechain(unittest.TestCase):
    def test_a_hand_edit_is_reported_then_repaired(self):
        for newline in ("\n", "\r\n"):
            with self.subTest(newline=repr(newline)), tempfile.TemporaryDirectory() as tmp:
                d = write_run(Path(tmp), newline)
                log = d / "log.jsonl"
                edited = log.read_bytes().replace(b"Dr Smith", b"their advisor")
                log.write_bytes(edited)
                code, text = run_main(d)
                self.assertEqual(code, 2)
                self.assertIn("FIX log.jsonl: the hash chain breaks at line 3", text)
                code, text = run_main(d, "--rechain")
                self.assertEqual(code, 0)
                self.assertIn("2 hash(es) updated in 4 lines", text)
                after = log.read_bytes()
                self.assertEqual(after.count(newline.encode()), 4)
                strip = re.compile(rb'"prev_sha256":(null|"[0-9a-f]+")')
                self.assertEqual(strip.sub(b"", after), strip.sub(b"", edited))   # nothing else changed
                self.assertEqual(run_main(d)[0], 0)

    def test_a_real_log_validates_after_rechain(self):
        from harness.agents.proposed.log import RunLog
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            (d / "trajectory.json").write_text("[]", encoding="utf-8")
            log = RunLog(d / "log.jsonl")
            log.append("user_message", "user", Message(text="Only RCTs, my advisor Dr Smith says"), turn=1)
            log.append("gate_response", "user", GateResponse.model_validate(RESPONSE), turn=1)
            log.append("agent_message", "node:respond", Message(text="Kept RCTs, as Dr Smith wants."), turn=1)
            path = d / "log.jsonl"
            path.write_text(path.read_text(encoding="utf-8").replace("Dr Smith", "their advisor"), encoding="utf-8")
            self.assertTrue(chain_errors(path.read_text(encoding="utf-8").splitlines()))
            self.assertEqual(review_text.rechain(d)[0], True)
            lines = path.read_text(encoding="utf-8").splitlines()
            self.assertEqual(chain_errors(lines), [])
            self.assertNotIn("Dr Smith", path.read_text(encoding="utf-8"))
            self.assertIn('"smith": 1 place(s)', review_text.find_report(d, ["smith"]))   # the query is left
            self.assertEqual(RunLog(path).seq, 3)                         # the agent's own reader still works

    def test_nothing_changes_when_it_cannot_repair(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = write_run(Path(tmp))
            log = d / "log.jsonl"
            broken = log.read_bytes().replace(b"Dr Smith", b'Dr "Smith', 1)   # an unescaped quote
            log.write_bytes(broken)
            code, text = run_main(d, "--rechain")
            self.assertEqual(code, 2)
            self.assertIn("line 2 isn't valid JSON", text)
            self.assertEqual(log.read_bytes(), broken)
            log.unlink()
            self.assertEqual(run_main(d, "--rechain"), (0, f"{d}: no log.jsonl (a baseline run has none): "
                                                           "nothing to do\n"))


if __name__ == "__main__":
    unittest.main()
