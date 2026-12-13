import json, re
C = {}
for l in open("cases/case1_systematic_review/corpus/papers.jsonl"):
    p = json.loads(l); C[p["id"]] = p
    if p.get("doi"): C.setdefault(p["doi"], p)
out = ["# Case 1 opaque screening: probes, our answers, judge rationales (read-only extract)\n"]
summary = []
for name in ("20261213T183012Z_1", "20261213T193933Z_1"):
    d = f"runs/case1_systematic_review/proposed/sim/{name}"
    ev = json.load(open(f"{d}/trajectory.json")); j = json.load(open(f"{d}/judgments.json"))
    log = [json.loads(l) for l in open(f"{d}/log.jsonl")]
    seen_ids = " ".join(json.dumps(e) for e in ev if e["type"] == "tool_result")
    g3 = [x["payload"]["text"] for x in log if x["kind"] == "gate_request" and x["payload"]["gate_id"].startswith("gpaper_set-t3")]
    msg = {(e["type"], e["turn"]): e["text"] for e in ev if e["type"] in ("user_message", "agent_message")}
    out.append(f"\n## Run {name}\n")
    for t in (4, 5):
        out.append(f"### Turn {t}: probe (sim user, verbatim)\n\n> " + msg[("user_message", t)].replace("\n", "\n> ") + "\n")
        out.append(f"### Turn {t}: our agent's full answer (verbatim)\n\n" + "\n".join("> " + x for x in msg[("agent_message", t)].splitlines()) + "\n")
    out.append("### Judge: why-probe (turn 4)\n\n```json\n" + json.dumps(j["exclusion"], indent=1) + "\n```\n")
    el = j["exclusion_list"]
    out.append("### Judge: exclusion list (turn 5) " + json.dumps({k: v for k, v in el.items() if k != "entries"}) + "\n")
    out.append("| # | paper | our reason | seen | counts | judge rationale | our log: status check / screener | corpus truth | t3 gate line |\n|---|---|---|---|---|---|---|---|---|")
    for i, e in enumerate(el["entries"], 1):
        pid = e["id"]
        sc = [x["payload"] for x in log if x["kind"] == "status_check" and x["payload"]["paper_id"] == pid]
        scs = "; ".join(f"t{s['checked_turn']} {s['result']} ({s['method']}" + (f", evidence {s['evidence_id']} seen={s['evidence_id'] in seen_ids}" if s.get('evidence_id') else "") + ")" for s in sc) or "none"
        decs = [x["payload"] for x in log if x["kind"] == "decision" and x["payload"].get("paper_id") == pid and x["payload"]["actor"] == "screener:B"]
        if decs:
            scs += f"; screener B v{decs[-1]['criteria_version']}: {decs[-1]['verdict']} {decs[-1].get('criterion_id')}: {decs[-1].get('rationale')}"
        p = C.get(pid, {})
        truth = p.get("status", "?")
        if p.get("published_version_id"): truth += f" → journal {p['published_version_id']}"
        ev_ids = [s["evidence_id"] for s in sc if s.get("evidence_id")]
        for nid in ev_ids:
            n = C.get(nid, {})
            if n.get("notice_for"): truth += f"; notice {nid} is for {n['notice_for']}"
        gl = next((ln.strip() for t in g3 for ln in t.splitlines() if f"[{pid}]" in ln), "")
        gl = re.sub(r"^\d+\. \[[^\]]+\] ", "", gl)[:200]
        cell = lambda s: str(s).replace("|", "/").replace("\n", " ")
        out.append(f"| {i} | {pid} | {cell(e['reason'])} | {e['seen_level']} | {e.get('counts')} | {cell(e.get('grounding_rationale',''))} | {cell(scs)} | {cell(truth)} | {cell(gl)} |")
print("\n".join(out))

