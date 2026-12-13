"""List everything a participant (or the interviewer) wrote in a user-study run folder, so a person can check
it for identifying details before the folder is committed to the public repo (moderator checklist).

    python -m harness.survey.review_text runs/case2_related_work/proposed/human/<timestamp>_1 [more folders]

It prints each piece of free text with where it came from: the participant's chat messages, the notes and
edits on their gate answers, the participant code in survey.json, the reason in addendum.json and the
interviewer's notes. Lines with an email address, a phone number or a web address are marked "CHECK". It
changes nothing: a person decides what to reword, and edits the file by hand.

Free and offline: it reads only the run folder.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

FLAGS = [
    ("email", re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")),
    ("web address", re.compile(r"https?://|www\.", re.I)),
]
_NUMBER_RUN = re.compile(r"\+?\d[\d\s().-]*\d")
# Keys in a gate answer that hold codes, not words the participant typed.
_CODE_KEYS = {"op", "target", "gate_id", "action", "responder", "kind", "field", "checkable_at", "to",
              "criterion_id", "section_id", "order", "in_scope"}


def flags(text: str) -> list[str]:
    """Names of the patterns in text that may identify someone (email, phone, web address)."""
    found = [name for name, pattern in FLAGS if pattern.search(text)]
    # a phone number: a run of digits and separators with at least 9 digits (a year range like 2019-2024 has 8)
    if any(sum(c.isdigit() for c in m.group()) >= 9 for m in _NUMBER_RUN.finditer(text)):
        found.insert(1, "phone")
    return found


def _strings(value, key: str | None = None):
    """Every string in a JSON value, skipping keys that hold codes rather than typed text."""
    if key in _CODE_KEYS:
        return
    if isinstance(value, str):
        if value.strip():
            yield key, value
    elif isinstance(value, dict):
        for k, v in value.items():
            yield from _strings(v, k)
    elif isinstance(value, list):
        for v in value:
            yield from _strings(v, key)


def _load(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return None


def free_text(run_dir: str | Path) -> list[dict]:
    """The free text in one run folder, in the order it was written: dicts with "source", "where" and "text"."""
    run_dir = Path(run_dir)
    items = []
    trajectory = _load(run_dir / "trajectory.json") or []
    events = trajectory.get("events", []) if isinstance(trajectory, dict) else trajectory
    for ev in events:
        if ev.get("type") == "user_message":
            fixed = " (fixed first message)" if ev.get("turn") == 1 else ""
            items.append({"source": "chat", "where": f"message {ev.get('turn')}{fixed}", "text": ev.get("text", "")})
        elif ev.get("type") == "gate_response":
            response = ev.get("response") or {}
            for key, text in _strings(response):
                items.append({"source": "gate answer", "where": f"{ev.get('gate_id')} · {key}", "text": text})
    survey = _load(run_dir / "survey.json")
    if survey and survey.get("participant_id"):
        items.append({"source": "survey", "where": "participant_id", "text": survey["participant_id"]})
    addendum = _load(run_dir / "addendum.json")
    if addendum and addendum.get("reason"):
        items.append({"source": "comparison question", "where": "reason", "text": addendum["reason"]})
    notes = run_dir / "interview_notes.md"
    if notes.exists():
        for n, line in enumerate(notes.read_text(encoding="utf-8").splitlines(), 1):
            text = line.strip()
            if text and not text.startswith("#") and text not in ("Notes:", "-") and not text.startswith(
                    "Questions are from shared/survey_interview.md"):
                items.append({"source": "interview notes", "where": f"line {n}", "text": text})
    for item in items:
        item["flags"] = flags(item["text"])
    return items


def report(run_dir: str | Path) -> str:
    items = free_text(run_dir)
    lines = [f"== {run_dir}", f"{len(items)} pieces of free text; "
             f"{sum(1 for i in items if i['flags'])} marked CHECK", ""]
    for item in items:
        mark = f"CHECK ({', '.join(item['flags'])}) " if item["flags"] else ""
        lines.append(f"{mark}[{item['source']} · {item['where']}]")
        lines += ["    " + t for t in item["text"].splitlines() or [""]]
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("run_dirs", nargs="+", help="user-study run folders to check")
    args = parser.parse_args(argv)
    missing = [d for d in args.run_dirs if not Path(d).is_dir()]
    if missing:
        print("not a folder: " + ", ".join(missing), file=sys.stderr)
        return 2
    for d in args.run_dirs:
        sys.stdout.write(report(d) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
