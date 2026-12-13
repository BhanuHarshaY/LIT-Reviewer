"""Shared helpers for the final-runs analysis scripts (read-only: no API calls, no score changes).

Run every script from the repo root inside the container, e.g.
    docker compose run --rm -T harness python design/final_runs_analysis/scripts/claims_by_section.py
"""
import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from harness.tools.mock_search import MockSearch  # noqa: E402

CASES = ["case1_systematic_review", "case2_related_work", "case3_field_map"]
OUR_RUNS = ["20261213T183012Z_1", "20261213T193933Z_1"]
SHORT = {"20261213T183012Z_1": "b1", "20261213T193933Z_1": "b2"}


def load_case(case: str):
    c = yaml.safe_load((ROOT / "cases" / case / "case.yaml").read_text())
    tools = MockSearch(ROOT / "cases" / case / "corpus" / "papers.jsonl", ranking=c.get("search_ranking", "bm25"))
    return c, tools


def run_dirs(case: str, agent: str) -> list[Path]:
    base = ROOT / "runs" / case / agent / "sim"
    if agent == "proposed":
        return [base / n for n in OUR_RUNS]
    return sorted(p for p in base.glob("2026111*") if p.is_dir())


def label(d: Path) -> str:
    return SHORT.get(d.name, "run " + d.name.rsplit("_", 1)[-1])


def read(d: Path, name: str):
    return json.loads((d / name).read_text())


def read_log(d: Path) -> list[dict]:
    return [json.loads(line) for line in (d / "log.jsonl").read_text().splitlines() if line.strip()]


def agent_messages(events: list[dict]) -> dict[int, str]:
    out: dict[int, str] = {}
    for e in events:
        if e["type"] == "agent_message" and e.get("text"):
            out[e["turn"]] = (out.get(e["turn"], "") + "\n\n" + e["text"]).strip()
    return out


_HEAD = re.compile(r"^(#{1,6})\s+(.*)$", re.M)


def section(agent: str, text: str, pos: int) -> tuple[str, str]:
    """(category, heading) of the character at pos in an agent message.

    Our agent's report: synthesis sections, then the fixed appendix headings "What changed in the paper set",
    "Methods and coverage", "Outside your scope", and a "Not done this turn" line. Text before any heading (a
    direct answer to a follow-up, or the opening summary) is "other: no heading".
    Baseline: everything under a heading is synthesis unless the heading names exclusions, methods or notes;
    text before any heading is "other: no heading"."""
    if pos < 0:
        return "other: not located", ""
    heads = [(m.start(), m.group(2).strip()) for m in _HEAD.finditer(text) if m.start() <= pos]
    head_pos, head = heads[-1] if heads else (-1, "")
    if agent == "proposed":
        nd = [m.start() for m in re.finditer(r"^\s*(\*\*)?Not done this turn", text, re.M)]
        if any(head_pos < s <= pos for s in nd):
            return "not_done", "Not done this turn"
        if not head:
            return "other: no heading", ""
        if head.startswith("What changed in the paper set"):
            return "what_changed", head
        if head.startswith("Outside your scope"):
            return "outside_scope", head
        if head.startswith("Methods and coverage"):
            return "methods", head
        if head.startswith("Your question"):
            return "other: Your question", head
        return "synthesis", head
    if not head:
        return "other: no heading", ""
    if re.search(r"exclu|method|search strateg|notes for you|suggestion", head, re.I):
        return "other: exclusions/methods/notes", head
    return "synthesis", head


def locate(text: str, unit: str) -> int:
    pos = text.find(unit)
    if pos < 0:
        pos = text.find(unit[:60])
    return pos


def md_cell(s) -> str:
    return str(s if s is not None else "").replace("|", "\\|").replace("\n", " ")
