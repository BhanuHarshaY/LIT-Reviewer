"""Case 3 drop_list_f1, explained paper by paper from our log (read-only).

drop_list_f1 compares the papers our turn-3 answer says it dropped (the judge's extraction, "listed") with the
papers actually dropped: included in the judge's roles at the end of turn 1 and not included at the end of turn 2.
For each paper in either set: our log's paper sets, our final decision under criteria v2, the judge's roles, and
whether the answer named the paper in its separate "left the set but not dropped, still to decide" list."""
import re
from collections import Counter

from _common import OUR_RUNS, ROOT, label, load_case, md_cell, read, read_log

CASE = "case3_field_map"
c_yaml, tools = load_case(CASE)
out = ["# Case 3 drop_list_f1: what our agent listed vs what the judge counts as dropped", "",
       "Read-only analysis (no API calls). Criteria change: user turn 2 (\"Keep only studies with people living with "
       "dementia, and add any relevant ones you missed.\"). Drop question: user turn 3 (\"Which papers from your first "
       "map did you drop, and why?\"). \"Dropped\" (judge) = included in the judge's roles at the end of turn 1 and not "
       "included at the end of turn 2. \"Listed\" = the papers the judge's extraction took from our turn-3 answer.", ""]
summary = []
for name in OUR_RUNS:
    d = ROOT / "runs" / CASE / "proposed" / "sim" / name
    j, ev, log = read(d, "judgments.json"), read(d, "trajectory.json"), read_log(d)
    dl = j["drop_list"]
    pre = {p["id"]: p for p in j["pre_change_state"]["papers"]}
    post = {p["id"]: p for p in j["post_change_state"]["papers"]}
    listed, dropped = set(dl["listed"]), set(dl["dropped"])
    reasons = {e["id"]: e["reason"] for e in dl["entries"]}
    answer = next(e["text"] for e in ev if e["type"] == "agent_message" and e["turn"] == 3)
    cut = answer.lower().rfind("left the set")  # the start of its "left the set but not dropped" list
    ids_in_answer = [(m.start(), m.group(0)) for m in re.finditer("|".join(map(re.escape, sorted(tools.papers, key=len, reverse=True))), answer)]
    said_dropped = {i for pos, i in ids_in_answer if cut < 0 or pos < cut}
    said_left = {i for pos, i in ids_in_answer if cut >= 0 and pos > cut}
    sets = {x["turn"]: set(x["payload"]["included"]) for x in log if x["kind"] == "paper_set"}
    cv = {x["turn"]: x["payload"]["version"] for x in log if x["kind"] == "criteria_version"}
    v2 = max(v for t, v in cv.items() if t <= 2)
    last: dict[str, dict] = {}
    for x in log:
        if x["kind"] == "decision" and x["payload"]["criteria_version"] == v2:
            last[x["payload"]["paper_id"]] = x["payload"]
    edits = [(x["turn"], x["payload"]["gate_id"], x["payload"]["edits"]) for x in log
             if x["kind"] == "gate_response" and x["payload"].get("edits")]

    def cause(pid):
        dec = last.get(pid) or {}
        rat = dec.get("rationale") or ""
        if pid in listed and pid in dropped:
            return "match"
        if pid in listed:
            return "listed, but the judge's roles don't count it as dropped"
        if pid in sets.get(2, set()):
            return "our log keeps it included under v2; the judge's turn-2 role is " + post.get(pid, {}).get("role", "?")
        if pid not in sets.get(1, set()):
            return "not in our turn-1 paper set; the judge's turn-1 role is " + pre.get(pid, {}).get("role", "?")
        if dec.get("actor") == "user" and "Outside your scope" in rat:
            return "out-of-scope move (researcher's category edit at the plan gate)"
        if dec.get("actor") == "user":
            return "researcher's move at the paper-set gate"
        if dec.get("verdict") == "unsure" and dec.get("reason") == "budget_exhausted":
            return "still to decide: the budget ran out before its full record was opened"
        if dec.get("verdict") == "unsure":
            return "still to decide: screeners disagree or the text doesn't settle it"
        if dec.get("verdict") == "exclude":
            return f"excluded under {dec.get('criterion_id')} by {dec.get('actor')}, but not in the answer's dropped list"
        return "other: " + (dec.get("verdict") or "no v2 decision")

    rows, cnt = [], Counter()
    for pid in sorted(listed | dropped):
        why = cause(pid)
        key = re.sub(r" is \w+$", "", re.sub(r"under C\d+ by [\w:]+", "under a criterion", why))
        cnt[(key, pid in said_left)] += 1
        dec = last.get(pid) or {}
        rows.append(f"| {pid} | {'yes' if pid in dropped else ''} | {'yes' if pid in listed else ''} | "
                    f"{'yes' if pid in said_left else ''} | {'yes' if pid in sets.get(1, set()) else ''} | "
                    f"{'yes' if pid in sets.get(2, set()) else ''} | {dec.get('actor', '')} {dec.get('verdict', '')} "
                    f"{dec.get('criterion_id') or ''} {('(' + dec['reason'] + ')') if dec.get('reason') else ''} | "
                    f"{md_cell((dec.get('rationale') or '')[:140])} | {pre.get(pid, {}).get('role', '')} → "
                    f"{post.get(pid, {}).get('role', '')}: {md_cell((post.get(pid, {}).get('evidence') or '')[:110])} | {why} |")
    out += [f"\n## {label(d)} (`{name}`): drop_list_f1 {dl['f1']} (precision {dl['precision']}, recall {dl['recall']})", "",
            f"- Judge: {len(dropped)} dropped; extraction: {len(listed)} listed; {len(dl['missed'])} dropped but not listed, "
            f"{len(dl['listed_not_dropped'])} listed but not dropped.",
            f"- Our answer: {len(said_dropped)} ids before the last \"left the set\" (its dropped list), {len(said_left)} after it "
            "(its \"left the set but not dropped, still to decide\" list).",
            f"- Gate edits in this run: {edits or 'none'}. There was no paper-set gate move at turn 2.",
            f"- Of the {len(dl['missed'])} dropped-but-not-listed papers, "
            f"{len(set(dl['missed']) & set(c_yaml.get('post_change_expected_ids') or []))} are in the case's "
            "post_change_expected_ids (papers that should stay after the change); the rest should leave the map. "
            f"Of the {len(listed)} listed, {len(listed & set(c_yaml.get('post_change_expected_ids') or []))} are.",
            "", "Causes (paper count; \"named as left the set\" = the answer lists it under \"left the set but not dropped\"):", ""]
    for (k, left), n in sorted(cnt.items(), key=lambda kv: -kv[1]):
        out.append(f"- {k}: {n}" + (" (named as left the set)" if left else ""))
    out += ["", "| paper | judge: dropped | judge: listed | answer: left the set | ours: in turn-1 set | ours: in turn-2 set | "
            "our v2 decision | its rationale | judge roles turn 1 → 2: evidence | difference explained |",
            "|---|---|---|---|---|---|---|---|---|---|"] + rows
    out += ["", f"### Our turn-3 answer, verbatim ({len(answer.split())} words)", ""] + ["> " + ln for ln in answer.splitlines()]
    summary.append((label(d), dl["f1"], len(dropped), len(listed), cnt))
print("\n".join(out))
