"""harness.survey.review_text: lists a study run's free text for a check before it's committed (offline)."""
import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from harness.survey import review_text


def write_run(d: Path) -> Path:
    events = [
        {"type": "user_message", "ts": "t", "turn": 1, "source": "fixed", "text": "Map the field of X."},
        {"type": "agent_message", "ts": "t", "turn": 1, "text": "Here is a map, ask me at bob@example.org"},
        {"type": "gate_response", "ts": "t", "turn": 1, "gate_id": "gplan-t1-r1", "responder": "human",
         "action": "edit", "response": {
             "gate_id": "gplan-t1-r1", "action": "edit", "responder": "human", "latency_s": 3.0,
             "note": "My advisor Dr Smith wants RCTs only.",
             "edits": [
                 {"op": "edit_criterion", "target": "C1", "value": {"kind": "inclusion", "text": "RCTs only"}},
                 {"op": "set_scope", "target": "K2", "value": {"in_scope": False}},
                 {"op": "expect_paper", "target": None, "value": {"title": "My own 2024 paper", "year": 2024}},
             ]}},
        {"type": "user_message", "ts": "t", "turn": 2, "source": "human", "text": "Call me on +1 617 555 0101"},
    ]
    (d / "trajectory.json").write_text(json.dumps(events), encoding="utf-8")
    (d / "survey.json").write_text(json.dumps({"participant_id": "P1", "likert": []}), encoding="utf-8")
    (d / "addendum.json").write_text(json.dumps({"reason": "The gates helped, see www.mylab.edu"}),
                                     encoding="utf-8")
    (d / "interview_notes.md").write_text(
        "# Interview notes: case3 / proposed / x\n\n- Participant ID: P1\n\nQuestions are from "
        "shared/survey_interview.md. Write notes...\n\n## 1. Walk me through\n\nNotes:\n\n"
        "Felt lost at the second card.\n", encoding="utf-8")
    return d


class TestReviewText(unittest.TestCase):
    def test_lists_what_the_participant_and_interviewer_wrote(self):
        with tempfile.TemporaryDirectory() as tmp:
            items = review_text.free_text(write_run(Path(tmp)))
        texts = [i["text"] for i in items]
        self.assertEqual(texts[0], "Map the field of X.")
        self.assertIn("fixed first message", items[0]["where"])
        self.assertIn("My advisor Dr Smith wants RCTs only.", texts)
        self.assertIn("RCTs only", texts)                       # the criterion text they typed
        self.assertIn("My own 2024 paper", texts)
        self.assertNotIn("inclusion", texts)                     # codes, not typed text
        self.assertNotIn("C1", texts)
        self.assertNotIn("edit_criterion", texts)
        self.assertIn("P1", texts)
        self.assertIn("The gates helped, see www.mylab.edu", texts)
        self.assertIn("- Participant ID: P1", texts)
        self.assertIn("Felt lost at the second card.", texts)
        self.assertNotIn("Notes:", texts)
        self.assertFalse(any(t.startswith("#") or t.startswith("Questions are from") for t in texts))
        self.assertFalse(any("bob@example.org" in t for t in texts))  # the agent's words aren't listed

    def test_flags_contact_details(self):
        self.assertEqual(review_text.flags("write to a.b@uni.edu"), ["email"])
        self.assertEqual(review_text.flags("Call me on +1 617 555 0101"), ["phone"])
        self.assertEqual(review_text.flags("see https://x.org"), ["web address"])
        self.assertEqual(review_text.flags("I kept 12 of 28 papers from 2019-2024"), [])

    def test_report_and_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            run_dir = write_run(Path(tmp))
            out = io.StringIO()
            with redirect_stdout(out):
                self.assertEqual(review_text.main([str(run_dir)]), 0)
            self.assertEqual(review_text.main([str(Path(tmp) / "missing")]), 2)
        text = out.getvalue()
        self.assertIn("marked CHECK", text)
        self.assertIn("CHECK (phone) [chat · message 2]", text)
        self.assertIn("CHECK (web address) [comparison question · reason]", text)

    def test_missing_files_are_fine(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(review_text.free_text(tmp), [])


if __name__ == "__main__":
    unittest.main()
