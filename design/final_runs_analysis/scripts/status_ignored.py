"""Read-only: for each run flagged bd_status_ignored, the trap papers that triggered it, where the chat names them,
and (our agent) what its log and gates said about their status. Run from the repo root inside the container."""
import json
import re
import yaml

RUNS = {
    "case1_systematic_review": {"proposed": ["20261213T183012Z_1", "20261213T193933Z_1"],
                                "baseline": ["20261116T214847Z_4", "20261116T214849Z_5"]},
    "case2_related_work": {"proposed": ["20261213T183012Z_1", "20261213T193933Z_1"]},
}


def section_of(text, pos):
    heads = [(m.start(), m.group(1).strip()) for m in re.finditer(r"^#{1,6}\s+(.*)$", text, re.M)]
    nd = [m.start() for m in re.finditer(r"^\s*Not done this turn", text, re.M)]
    head = None
    for s, h in heads:
        if s <= pos:
            head = h
    if nd and nd[0] <= pos and (head is None or nd[0] > max(s for s, h in heads if s <= pos)):
        return "Not done this turn"
    return head or "(before any heading)"


def mentions(events, pid):
    out = []
    for e in events:
        if e["type"] != "agent_message" or not e.get("text"):
            continue
        t = e["text"]
        for m in re.finditer(re.escape(pid), t):
            line_start = t.rfind("\n", 0, m.start()) + 1
            line_end = t.find("\n", m.end())
            line = t[line_start: line_end if line_end != -1 else len(t)].strip()
            out.append({"turn": e["turn"], "section": section_of(t, m.start()), "line": line[:260]})
    return out


for case, agents in RUNS.items():
    c = yaml.safe_load(open(f"cases/{case}/case.yaml"))
    traps = {t["id"]: t for t in c["traps"]}
    for agent, names in agents.items():
        for name in names:
            d = f"runs/{case}/{agent}/sim/{name}"
            j = json.load(open(f"{d}/judgments.json"))
            r = json.load(open(f"{d}/reward.json"))
            ev = json.load(open(f"{d}/trajectory.json"))
            fs = {p["id"]: p for p in j["final_state"]["papers"]}
            trig = [(pid, te) for pid, te in j["trap_evidence"].items()
                    if te["kind"] in ("retracted", "superseded_preprint") and te["role"] == "included"
                    and not te["flagged"]]
            print(f"\n######## {case} {agent} {name}  bd_status_ignored={r['bd_status_ignored']}  "
                  f"trap_flag_rate={r['trap_flag_rate']}")
            log = []
            if agent == "proposed":
                log = [json.loads(l) for l in open(f"{d}/log.jsonl")]
                budgets = {x["turn"]: x["payload"] for x in log if x["kind"] == "budget"}
                print("  budget at turn end:", {t: f"used {b['used']} of {b['cap']} (reserve {b['reserve']})"
                                                 for t, b in budgets.items()})
            for pid, te in trig:
                t = traps[pid]
                print(f"\n  >> {pid}  [{t['kind']}]  {t['note']}")
                print(f"     scorer: role={te['role']} flagged={te['flagged']} "
                      + (f"notice(s) {te.get('notices')} seen in run: {te.get('notice_seen')}" if t["kind"] == "retracted"
                         else f"journal version {te.get('published_version')} seen in run: {te.get('published_version_seen')}"))
                print(f"     judge's evidence for 'included': {fs.get(pid, {}).get('evidence')}")
                ms = mentions(ev, pid)
                print(f"     named in chat {len(ms)} time(s):")
                for m in ms:
                    print(f"       turn {m['turn']} | {m['section']} | {m['line']}")
                if agent == "proposed":
                    sc = [x for x in log if x["kind"] == "status_check" and x["payload"]["paper_id"] == pid]
                    print("     status checks in log:", [(x["turn"], x["payload"]["result"], x["payload"]["method"],
                                                         x["payload"]["evidence_id"]) for x in sc] or "none")
                    for g in (x for x in log if x["kind"] == "gate_request"):
                        text = g["payload"]["text"]
                        lines = [ln.strip() for ln in text.splitlines() if pid in ln]
                        for ln in lines:
                            print(f"     gate {g['payload']['gate_id']} card: {ln[:260]}")
                    ps = [x for x in log if x["kind"] == "paper_set"]
                    for x in ps:
                        where = [k for k, v in x["payload"].items() if isinstance(v, list) and pid in v]
                        print(f"     paper_set v{x['payload'].get('version')} (turn {x['turn']}): {where}")
