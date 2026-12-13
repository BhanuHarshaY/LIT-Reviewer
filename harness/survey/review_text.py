"""Check a user-study run folder for identifying details before it is committed to the public repo
(moderator checklist).

    python -m harness.survey.review_text runs/case2_related_work/proposed/human/<timestamp>_1 [more folders]
    python -m harness.survey.review_text <folder> --find "Dr Smith" [--find "Smith lab"]
    python -m harness.survey.review_text <folder> --rechain

The first form prints each piece of free text with where it came from: the participant's chat messages, the
notes and edits on their gate answers (from trajectory.json and log.jsonl), the participant code in
survey.json, the reason in addendum.json and the interviewer's notes. Under each chat message and gate answer
it lists every other place in the folder that has the same words: log.jsonl keeps a copy of every message,
and the agent repeats what it was told in its searches, later cards and replies. Text with an email address,
a phone number or a web address is marked "CHECK". Lines marked "FIX" must be fixed before committing: no
trajectory.json, a file that isn't plain UTF-8 or valid JSON after a hand edit, a file the run didn't write
(a copy), or a broken log.jsonl hash chain. The exit status is 2 when there is a FIX line, else 0.

A person decides what to reword and edits the files by hand. The agent may also use a name in its own
wording, so --find lists every place a phrase appears, case ignored, to check it is gone. Each log.jsonl line
holds the hash of the line before (prev_sha256), so an edit there breaks the chain: --rechain recomputes the
hashes and changes nothing else. It is the only option that writes.

Free and offline: it reads only the run folder.
"""
from __future__ import annotations

import argparse
import codecs
import json
import re
import sys
from pathlib import Path

from ..contracts.log import line_sha256
from .survey import interview_template

# Everything a run folder can hold (recorder, proposed agent, survey, UI). Anything else is reported: an
# editor's or Explorer's copy would be committed and published with the rest.
RUN_FILES = {"trajectory.json", "reward.json", "config.json", "cost.json", "judgments.json", "log.jsonl",
             "survey.json", "study.json", "addendum.json", "interview_notes.md"}
CHECKPOINTS = "checkpoints.sqlite"   # and its -wal, -shm files: gitignored, never committed

_EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
_TLDS = ("com|org|net|edu|gov|mil|info|biz|io|ai|co|dev|app|me|us|uk|ca|au|nz|ie|de|fr|nl|be|ch|at|it|es|pt|"
         "se|no|dk|fi|pl|cz|in|cn|jp|kr|sg|hk|tw|br|mx|za")
# a scheme, www., or a bare domain such as github.com/name or mylab.edu (an email's domain is left to _EMAIL)
_WEB = re.compile(r"https?://|www\.|(?<![\w@.-])(?:[a-z0-9-]+\.)+(?:" + _TLDS + r")(?![\w-])", re.I)
# a phone number: digits with spaces, dots, slashes, brackets or dashes of any kind between them, not part of a
# longer token such as the paper id W2147377838
_NUMBER_RUN = re.compile(r"(?<![\w./-])\+?\d[\d \t\u00a0\u202f()./\u2010-\u2015\u2212-]*\d")
# Keys in a gate answer that hold codes, not words the participant typed.
_CODE_KEYS = {"op", "target", "gate_id", "action", "responder", "kind", "field", "checkable_at", "to",
              "criterion_id", "section_id", "order", "in_scope", "purpose"}
MIN_COPY_LEN = 4      # shorter answers ("ok") would match everywhere
MAX_COPIES_SHOWN = 6


def flags(text: str) -> list[str]:
    """Names of the patterns in text that may identify someone: email, phone, web address."""
    found = []
    if _EMAIL.search(text):
        found.append("email")
    # at least 9 digits in one run: a year range like 2019-2024 has 8
    if any(sum(c.isdigit() for c in m.group()) >= 9 for m in _NUMBER_RUN.finditer(text)):
        found.append("phone")
    if _WEB.search(text):
        found.append("web address")
    return found


def _strings(value, key: str | None = None):
    """(key, string) for every typed string in a gate answer, skipping keys that hold codes."""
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


def _all_strings(value):
    """Every string in a JSON value, keys included."""
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for k, v in value.items():
            yield k
            yield from _all_strings(v)
    elif isinstance(value, list):
        for v in value:
            yield from _all_strings(v)


def _decode(data: bytes) -> tuple[str, str | None]:
    """A file's text and, if it isn't saved as plain UTF-8, how it is saved instead."""
    if data.startswith((codecs.BOM_UTF16_LE, codecs.BOM_UTF16_BE)):
        return data.decode("utf-16", errors="replace"), "it is saved as UTF-16"
    if data.startswith(codecs.BOM_UTF8):
        return data[len(codecs.BOM_UTF8):].decode("utf-8", errors="replace"), "it is saved with a byte-order mark"
    try:
        return data.decode("utf-8"), None
    except UnicodeDecodeError:
        return data.decode("utf-8", errors="replace"), "it isn't saved as UTF-8"


def _lines(text: str) -> list[str]:
    """The lines of a file, whatever its line endings ("\\r\\n" on Windows)."""
    lines = [line[:-1] if line.endswith("\r") else line for line in text.split("\n")]
    while lines and not lines[-1].strip():
        lines.pop()
    return lines


def _events(trajectory) -> list:
    if isinstance(trajectory, dict):
        trajectory = trajectory.get("events", [])
    return [e for e in trajectory if isinstance(e, dict)] if isinstance(trajectory, list) else []


def _chain_break(lines: list[str]) -> int | None:
    """The first log.jsonl line (1-based) whose prev_sha256 isn't the hash of the line before, if any."""
    for i in range(1, len(lines)):
        try:
            prev = json.loads(lines[i]).get("prev_sha256")
        except (ValueError, AttributeError):
            return i + 1
        if prev != line_sha256(lines[i - 1]):
            return i + 1
    return None


class Folder:
    """One run folder, read once: its files' contents, every string in them by place, and what must be fixed."""

    def __init__(self, run_dir: str | Path):
        self.dir = Path(run_dir)
        self.json: dict = {}           # file name -> parsed JSON (log.jsonl: a list of (line number, entry))
        self.notes: list[str] = []     # interview_notes.md lines
        self.places: list[tuple[tuple, str, list[str], str]] = []   # (key, label, its strings, them joined, folded)
        self.problems: list[str] = []
        if not (self.dir / "trajectory.json").is_file():
            self.problems.append("no trajectory.json: this isn't a run folder, or the app stopped before the run "
                                 "ended. Check its files by hand (log.jsonl has every message) or ask the team.")
        first = ("trajectory.json", "log.jsonl")   # so copies are listed in that order
        for path in sorted(self.dir.iterdir(), key=lambda p: (p.name not in first, first.index(p.name)
                                                               if p.name in first else 0, p.name)):
            if path.name.startswith(CHECKPOINTS):
                continue
            if path.is_dir():
                self.problems.append(f"{path.name}/: a folder inside the run folder. Pass the run folder itself, "
                                     "runs/<case>/<agent>/human/<timestamp>_<n>.")
            elif path.name not in RUN_FILES:
                self.problems.append(f"{path.name}: not a file the run writes (a copy or a backup?). Move it out "
                                     "of runs/: everything there is committed and published.")
            else:
                self._read(path)

    def _read(self, path: Path) -> None:
        name = path.name
        text, bad = _decode(path.read_bytes())
        if bad and not (name.endswith(".md") and "byte-order mark" in bad):   # JSON readers fail on a BOM
            self.problems.append(f"{name}: {bad}. Save it again as UTF-8 (without BOM): other tools can't read it.")
        if name == "interview_notes.md":
            self.notes = _lines(text)
            for n, line in enumerate(self.notes, 1):
                self._place((name, n), f"{name} line {n}", [line])
        elif name == "log.jsonl":
            lines, entries = _lines(text), []
            for n, line in enumerate(lines, 1):
                try:
                    entry = json.loads(line)
                except ValueError as e:
                    self.problems.append(f"log.jsonl line {n} isn't valid JSON ({e.msg}, column {e.colno}). "
                                         "Fix that edit.")
                    continue
                entries.append((n, entry))
                kind = entry.get("kind", "?") if isinstance(entry, dict) else "?"
                self._place((name, n), f"log.jsonl line {n} ({kind})", list(_all_strings(entry)))
            self.json[name] = entries
            broken = None if len(entries) < len(lines) else _chain_break(lines)
            if broken:
                self.problems.append(f"log.jsonl: the hash chain breaks at line {broken} (a hand edit on that line "
                                     f"or the one before). Repair it: python -m harness.survey.review_text "
                                     f"--rechain {self.dir}")
        else:
            try:
                data = json.loads(text)
            except ValueError as e:
                self.problems.append(f"{name} isn't valid JSON (line {e.lineno}, column {e.colno}: {e.msg}). "
                                     "Fix that edit.")
                return
            self.json[name] = data
            if name == "trajectory.json":
                for i, ev in enumerate(_events(data)):
                    label = f"trajectory.json ({ev.get('type', '?')}, turn {ev.get('turn', '?')})"
                    self._place((name, i), label, list(_all_strings(ev)))
            else:
                self._place((name,), name, list(_all_strings(data)))

    def _place(self, key: tuple, label: str, strings: list[str]) -> None:
        self.places.append((key, label, strings, "\0".join(strings).casefold()))

    def find(self, phrase: str, skip: tuple | None = None) -> list[tuple[str, str]]:
        """(place, snippet) for every place whose text contains phrase, case ignored."""
        needle, found = phrase.casefold(), []
        for key, label, strings, folded in self.places:
            if key == skip or needle not in folded:
                continue
            for text in strings:
                at = text.casefold().find(needle)
                if at >= 0:
                    found.append((label, _snippet(text, at, len(needle))))
                    break
        return found


def _snippet(text: str, at: int, size: int, margin: int = 40) -> str:
    start, end = max(0, at - margin), min(len(text), at + size + margin)
    return ("…" if start else "") + " ".join(text[start:end].split()) + ("…" if end < len(text) else "")


def _template_lines(folder: Folder) -> set[str]:
    """interview_notes.md's lines as the template writes them, before any notes."""
    config = folder.json.get("config.json") if isinstance(folder.json.get("config.json"), dict) else {}
    return {line.strip() for line in interview_template(config, folder.dir.name).splitlines() if line.strip()}


def _pieces(folder: Folder) -> list[dict]:
    items, seen = [], set()

    def add(source, where, text, key=None, copies=True):
        if (source, where, text) in seen:
            return
        seen.add((source, where, text))
        items.append({"source": source, "where": where, "text": text, "key": key, "copies": copies})

    def chat(turn, text, key):
        fixed = turn == 1        # the case's fixed first message, sent for the participant
        add("chat", f"message {turn}{' (fixed first message)' if fixed else ''}", text, key, copies=not fixed)

    for i, ev in enumerate(_events(folder.json.get("trajectory.json"))):
        if ev.get("type") == "user_message":
            chat(ev.get("turn"), ev.get("text") or "", ("trajectory.json", i))
        elif ev.get("type") == "gate_response":
            for key, text in _strings(ev.get("response") or {}):
                add("gate answer", f"{ev.get('gate_id')} · {key}", text, ("trajectory.json", i))
    for n, entry in folder.json.get("log.jsonl", []):    # the same messages; more if the trajectory is missing
        payload = entry.get("payload") if isinstance(entry, dict) else None
        if not isinstance(payload, dict):
            continue
        if entry.get("kind") == "user_message":
            chat(entry.get("turn"), payload.get("text") or "", ("log.jsonl", n))
        elif entry.get("kind") == "gate_response":
            for key, text in _strings(payload):
                add("gate answer", f"{payload.get('gate_id')} · {key}", text, ("log.jsonl", n))
    survey = folder.json.get("survey.json")
    if isinstance(survey, dict) and survey.get("participant_id"):
        add("survey", "participant_id", str(survey["participant_id"]), copies=False)
    addendum = folder.json.get("addendum.json")
    if isinstance(addendum, dict) and addendum.get("reason"):
        add("comparison question", "reason", str(addendum["reason"]), copies=False)
    template = _template_lines(folder)
    for n, line in enumerate(folder.notes, 1):
        text = line.strip()
        if text and text not in template and not text.startswith("# Interview notes: "):
            add("interview notes", f"line {n}", text, copies=False)
    return items


def check(run_dir: str | Path) -> tuple[list[dict], list[str]]:
    """(the pieces of free text, the problems to fix before committing) for one run folder. Each piece is a
    dict with "source", "where", "text", "flags" and "copies" (the other places with the same words)."""
    folder = Folder(run_dir)
    items = _pieces(folder)
    for item in items:
        item["flags"] = flags(item["text"])
        text = item["text"].strip()
        found = folder.find(text, skip=item["key"]) if item["copies"] and len(text) >= MIN_COPY_LEN else []
        item["copies"] = [label for label, _ in found]
        del item["key"]
    return items, folder.problems


def free_text(run_dir: str | Path) -> list[dict]:
    """The free text in one run folder, in the order it was written (see check)."""
    return check(run_dir)[0]


def report(run_dir: str | Path) -> tuple[str, bool]:
    """The printed check of one folder, and whether it has nothing to fix."""
    items, problems = check(run_dir)
    lines = [f"== {run_dir}"] + [f"FIX {p}" for p in problems]
    lines += [f"{len(items)} pieces of free text; {sum(1 for i in items if i['flags'])} marked CHECK", ""]
    for item in items:
        mark = f"CHECK ({', '.join(item['flags'])}) " if item["flags"] else ""
        lines.append(f"{mark}[{item['source']} · {item['where']}]")
        lines += ["    " + t for t in item["text"].splitlines() or [""]]
        copies = item["copies"]
        if copies:
            more = len(copies) - MAX_COPIES_SHOWN
            lines.append("    also in: " + "; ".join(copies[:MAX_COPIES_SHOWN]) +
                         (f"; and {more} more (--find lists them)" if more > 0 else ""))
    return "\n".join(lines) + "\n", not problems


def find_report(run_dir: str | Path, phrases: list[str]) -> str:
    folder = Folder(run_dir)
    lines = [f"== {run_dir}"]
    for phrase in phrases:
        found = folder.find(phrase)
        lines.append(f'"{phrase}": ' + (f"{len(found)} place(s)" if found else "not found"))
        lines += [f"    {label}: {snippet}" for label, snippet in found]
    return "\n".join(lines) + "\n"


_PREV = re.compile(r'("prev_sha256"\s*:\s*)(null|"[^"]*")')


def rechain(run_dir: str | Path) -> tuple[bool, str]:
    """Recompute log.jsonl's prev_sha256 values after a hand edit, changing nothing else: (ok, message)."""
    path = Path(run_dir) / "log.jsonl"
    if not path.is_file():
        return True, "no log.jsonl (a baseline run has none): nothing to do"
    text, _ = _decode(path.read_bytes())
    newline = "\r\n" if "\r\n" in text else "\n"
    out, prev, changed = [], None, 0
    for n, line in enumerate(_lines(text), 1):
        try:
            entry = json.loads(line)
        except ValueError as e:
            return False, f"line {n} isn't valid JSON ({e.msg}, column {e.colno}). Fix that edit first; nothing changed."
        found = list(_PREV.finditer(line))
        if not isinstance(entry, dict) or "prev_sha256" not in entry or len(found) != 1:
            return False, f"line {n} has no single prev_sha256 field. Undo the edit to it; nothing changed."
        want = "null" if prev is None else f'"{prev}"'
        new = line[:found[0].start(2)] + want + line[found[0].end(2):]
        changed += new != line
        out.append(new)
        prev = line_sha256(new)
    path.write_bytes("".join(line + newline for line in out).encode("utf-8"))
    return True, f"{changed} hash(es) updated in {len(out)} lines; the chain is whole"


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):   # a name in any script prints, even into a cp1252 pipe
        try:
            stream.reconfigure(errors="backslashreplace")
        except (AttributeError, ValueError):
            pass
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("run_dirs", nargs="+", help="user-study run folders to check")
    parser.add_argument("--find", action="append", metavar="PHRASE",
                        help="list every place in the folder where PHRASE appears, case ignored (repeatable)")
    parser.add_argument("--rechain", action="store_true",
                        help="after editing log.jsonl by hand: recompute its hash chain")
    args = parser.parse_args(argv)
    if args.find and args.rechain:
        parser.error("use --find or --rechain, not both")
    missing = [d for d in args.run_dirs if not Path(d).is_dir()]
    if missing:
        print("not a folder: " + ", ".join(missing), file=sys.stderr)
        return 2
    status = 0
    for d in args.run_dirs:
        if args.rechain:
            ok, message = rechain(d)
            print(f"{d}: {message}")
        elif args.find:
            sys.stdout.write(find_report(d, args.find) + "\n")
            ok = True
        else:
            text, ok = report(d)
            sys.stdout.write(text + "\n")
        status = status if ok else 2
    if not (args.find or args.rechain):
        print("Reword names of people, labs, universities and titles of the participant's own work in every place "
              "listed, then check each is gone with --find \"<the words>\" (the agent may have used them in its own "
              "wording). After editing log.jsonl, run --rechain. Then run this again: no FIX lines may be left.")
    return status


if __name__ == "__main__":
    raise SystemExit(main())
