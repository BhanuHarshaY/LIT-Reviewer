"""recall_gold: where each missed gold paper was lost (read-only).

For every findable gold paper (trial) not in a run's final included set (the judge's final roles, mapped to trials
with report_of, exactly as recall_gold counts): what the agent's tools returned for it (or any other report of the
trial), and for our agent what its log decided. For a paper no tool ever returned: its best rank in the run's own
searches (BM25, with each search's year filter) against the number of results that search asked for."""
import re
from collections import Counter

from _common import CASES, label, load_case, md_cell, read, read_log, run_dirs
from harness.metrics import core
from harness.metrics.score import _seen_views

out = ["# recall_gold: where each missed gold paper was lost", "",
       "Read-only analysis (no API calls). Seen level = the most the agent's tools showed of the paper (or another "
       "report of the same trial) during the run: title (a reference or citation list), snippet (a search result) or "
       "full (get_paper). Rank = its best position in the run's own searches, against the number of results that search "
       "returned. For our agent, \"decision\" is its final screening decision under its last criteria version.", ""]
totals = {}


def best_rank(tools, events, ids):
    best = None
    for e in events:
        if e["type"] != "tool_call" or e.get("name") != "search_papers":
            continue
        q = e.get("input") or {}
        yf, limit = q.get("year_from"), min(int(q.get("limit") or 20), 50)
        ranked = [pid for _s, pid in tools.rank(q.get("query") or "")
                  if yf is None or (tools.papers[pid].get("year") or 0) >= yf]
        for pid in ids:
            if pid in ranked:
                r = ranked.index(pid) + 1
                if best is None or r < best[0]:
                    best = (r, limit, q.get("query"))
    return best


for case in CASES:
    c_yaml, tools = load_case(case)
    report_of = c_yaml.get("report_of") or {}
    gold = [g for g in c_yaml["gold_ids"] if g in tools.papers]
    out.append(f"\n## {case}: {len(gold)} findable gold papers\n")
    for agent in ("proposed", "baseline"):
        cats = Counter()
        n_runs = 0
        for d in run_dirs(case, agent):
            n_runs += 1
            j, r, ev = read(d, "judgments.json"), read(d, "reward.json"), read(d, "trajectory.json")
            roles = {p["id"]: p for p in j["final_state"]["papers"]}
            inc = core.to_trials(core.included_set({k: v["role"] for k, v in roles.items()}), report_of)
            missed = [g for g in gold if g not in inc]
            seen = _seen_views(tools, ev, 10 ** 6)
            log = read_log(d) if agent == "proposed" else []
            sets = {x["turn"]: set(x["payload"]["included"]) for x in log if x["kind"] == "paper_set"}
            final_set = sets[max(sets)] if sets else set()
            last = {}
            for x in log:
                if x["kind"] == "decision":
                    p = x["payload"]
                    if p["paper_id"] not in last or p["criteria_version"] >= last[p["paper_id"]]["criteria_version"]:
                        last[p["paper_id"]] = p
            out.append(f"\n### {agent} {label(d)} (`{d.name}`): recall_gold {r['recall_gold']}, "
                       f"{len(missed)} missed of {len(gold)}\n")
            if not missed:
                continue
            out.append("| gold paper | other reports | seen | best search rank | judge's final role: evidence | "
                       + ("our final paper set | our decision | its rationale | " if agent == "proposed" else "")
                       + "where it was lost |")
            out.append("|---|---|---|---|---|" + ("---|---|---|" if agent == "proposed" else "") + "---|")
            for g in missed:
                ids = [g] + [k for k, v in report_of.items() if v == g]
                lv = max((seen.get(i) for i in ids if seen.get(i)), key=lambda s: {"title": 1, "snippet": 2, "full": 3}[s],
                         default=None)
                hidden = any(tools.papers[i].get("hidden_from_search") for i in ids)
                br = best_rank(tools, ev, ids)
                role = next((roles[i] for i in ids if i in roles), {})
                dec = next((last[i] for i in ids if i in last), {})
                in_final = any(i in final_set for i in ids)
                if agent == "proposed":
                    if in_final:
                        where = "metric or judge: in our final paper set, but the judge's role isn't 'included'"
                    elif lv is None:
                        where = "never returned by a tool"
                    elif not dec:
                        where = f"returned ({lv}), never screened"
                    elif dec["actor"] == "user" and "set out of scope" in (dec.get("rationale") or ""):
                        where = ("out of scope via its category: our agent put it in " + dec.get("category_id", "?")
                                 + ", a category set out of scope at a plan gate")
                    elif dec["actor"] == "user":
                        where = "researcher's move at the paper-set gate"
                    elif dec["actor"] == "status":
                        m = re.search(r"Notice found: (\S+?)(?: \(|$)", dec.get("rationale") or "")
                        nid = m.group(1) if m else None
                        owner = (tools.papers.get(nid) or {}).get("notice_for") if nid else None
                        where = ("excluded by the status check: the notice it matched is its own" if owner in ids else
                                 f"excluded by the status check: the notice it matched ({nid}) is for {owner}, not this paper"
                                 if nid else "excluded by the status check: " + (dec.get("rationale") or "")[:80])
                    elif dec["verdict"] == "unsure" and dec.get("reason") == "budget_exhausted":
                        where = "left unsure: budget ran out before the full record"
                    elif dec["verdict"] == "unsure":
                        where = "left unsure: screeners split / text doesn't settle it"
                    elif dec["verdict"] == "exclude":
                        where = f"excluded by {dec['actor']} under {dec.get('criterion_id')}"
                    else:
                        where = f"other: decision {dec['verdict']} but not in the final set"
                else:
                    if lv is None:
                        where = "never returned by a tool"
                    elif lv == "title":
                        where = "returned in a reference/citation list only, never opened"
                    elif lv == "snippet":
                        where = "returned as a search snippet, never opened"
                    else:
                        where = "opened (get_paper), not included"
                    if lv is not None and role.get("role") == "excluded":
                        where += "; the report excludes it"
                key = where
                if where.startswith("excluded by the status check: the notice it matched ("):
                    key = "excluded by the status check: a notice for another paper"
                elif where.startswith("out of scope via its category"):
                    key = "out of scope via its category (plan gate)"
                elif where.startswith("excluded by ") and " under " in where:
                    key = "excluded by a screener (" + where.split(" under ")[1] + ")"
                cats[key] += 1
                rank = "hidden from search" if hidden else (f"{br[0]} (of {br[1]} returned)" if br else "no search matched")
                cells = [g, ", ".join(ids[1:]) or "", lv or "never", rank,
                         md_cell(f"{role.get('role', 'not named')}: {(role.get('evidence') or '')[:100]}")]
                if agent == "proposed":
                    cells += ["yes" if in_final else "", f"{dec.get('actor', '')} {dec.get('verdict', '')} "
                              f"{dec.get('criterion_id') or ''} {('(' + dec['reason'] + ')') if dec.get('reason') else ''}",
                              md_cell((dec.get("rationale") or "")[:140])]
                cells.append(where)
                out.append("| " + " | ".join(cells) + " |")
        totals[(case, agent)] = (cats, n_runs)

out += ["", "## Summary: missed gold papers by where they were lost (summed over runs)", ""]
for case in CASES:
    out.append(f"\n### {case}\n")
    out.append("| where it was lost | ours (2 runs) | baseline (5 runs) |")
    out.append("|---|---|---|")
    o, b = totals[(case, "proposed")][0], totals[(case, "baseline")][0]
    for k in sorted(set(o) | set(b), key=lambda k: -(o.get(k, 0) + b.get(k, 0))):
        out.append(f"| {k} | {o.get(k, 0)} | {b.get(k, 0)} |")
print("\n".join(out))
