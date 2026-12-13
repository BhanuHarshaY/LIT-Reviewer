"""claim_support_rate by the part of the chat each sampled claim came from (read-only).

For our six final runs: every sampled claim (the up-to-40 candidates the judge labelled; the first 15 checkable
ones are "counted" and make claim_support_rate), its section, label and the judge's rationale. Then the support
rate per section, for ours and for the 15 stored baseline sim runs."""
from collections import defaultdict

from _common import CASES, agent_messages, label, load_case, locate, md_cell, read, run_dirs, section
from harness.metrics import core
from harness.metrics.score import MAX_CONTEXT_PAPERS, _claim_context

CATS = ["synthesis", "what_changed", "outside_scope", "methods", "not_done", "other: Your question",
        "other: no heading", "other: exclusions/methods/notes", "other: not located"]

out_runs, summary = [], {}
ctx_rows = []
shown_split = {}
for case in CASES:
    c_yaml, tools = load_case(case)
    for agent in ("proposed", "baseline"):
        agg = defaultdict(lambda: {"cnt": 0, "cnt_sup": 0, "chk": 0, "chk_sup": 0, "nac": 0})
        split = defaultdict(lambda: [0, 0])  # (section, all cited shown?) -> [supported, counted]
        for d in run_dirs(case, agent):
            j, r, ev = read(d, "judgments.json"), read(d, "reward.json"), read(d, "trajectory.json")
            msgs = agent_messages(ev)
            # The judge's paper context, rebuilt exactly as score.py builds it (deterministic, no API call).
            pinned = sorted(core.pair_papers(c_yaml)) if j.get("pair_claims") else []
            sent = [u for u in j["claims"] if not u.get("foreign_ids")]
            shown = {p["id"] for p in _claim_context(tools, sent, pinned)}
            n_cited = len({i for u in sent for i in u["cited_ids"]} | set(pinned))
            counted = [u for u in j["claims"] if u.get("counted")]
            ctx_rows.append((case, agent, label(d), n_cited, len(shown),
                             sum(all(i in shown for i in u["cited_ids"]) for u in counted), len(counted)))
            rows, cnt, sup = [], 0, 0
            for i, c in enumerate(j["claims"], 1):
                text = msgs.get(c["turn"], "")
                cat, head = section(agent, text, locate(text, c["text"]))
                a = agg[cat]
                lab = c.get("label")
                if lab == "not_a_claim":
                    a["nac"] += 1
                elif lab:
                    a["chk"] += 1
                    a["chk_sup"] += lab == "supported"
                vis = ("all" if all(i in shown for i in c["cited_ids"]) else
                       "none" if not any(i in shown for i in c["cited_ids"]) else "some")
                if c.get("counted"):
                    sp = split[(cat, vis == "all")]
                    sp[0] += lab == "supported"
                    sp[1] += 1
                    a["cnt"] += 1
                    a["cnt_sup"] += lab == "supported"
                    cnt += 1
                    sup += lab == "supported"
                rows.append((i, c["turn"], cat, head, c.get("counted"), lab, c.get("cited_ids"), c["text"],
                             c.get("rationale", ""), c.get("weak_check", ""), vis))
            check = None if not cnt else round(sup / cnt, 4)
            if agent == "proposed":
                out_runs.append(f"\n### {case} {label(d)} (`{d.name}`): claim_support_rate {r['claim_support_rate']} "
                                f"(recomputed from the counted claims: {check})\n")
                out_runs.append("| # | turn | section | heading | counted | label | cited | cited shown to judge | claim | judge rationale |")
                out_runs.append("|---|---|---|---|---|---|---|---|---|---|")
                for i, t, cat, head, counted, lab, cited, txt, rat, weak, vis in rows:
                    out_runs.append(f"| {i} | {t} | {cat} | {md_cell(head[:60])} | {'yes' if counted else ''} | {lab} | "
                                    f"{md_cell(', '.join(cited or []))} | {vis} | {md_cell(txt)} | {md_cell(rat)}"
                                    f"{' (' + md_cell(weak) + ')' if weak else ''} |")
        summary[(case, agent)] = agg
        shown_split[(case, agent)] = split


def rate(s, n):
    return "—" if not n else f"{s}/{n} = {s / n:.2f}"


lines = ["# claim_support_rate by section of the chat",
         "",
         "Read-only analysis of the scored runs (no API calls). Each run's judge labels up to 40 sampled statements "
         "that cite a corpus id (fixed-seed order); the first 15 checkable ones (supported, unsupported, misattributed) "
         "are **counted** and make `claim_support_rate`. A statement's section is where it sits in the agent message "
         "of its turn (rules in `scripts/_common.py`, `section`).",
         "",
         "## Support rate per section",
         "",
         "Counted = the claims that make the metric. All checkable = every labelled claim among the up-to-40 sampled, "
         "a larger sample from the same draw. not_a_claim = sampled statements the judge found nothing checkable in.",
         ""]
for case in CASES:
    lines.append(f"\n### {case}\n")
    lines.append("| Section | Ours: counted supported | Ours: all checkable supported | Ours: not_a_claim | "
                 "Baseline: counted supported | Baseline: all checkable supported | Baseline: not_a_claim |")
    lines.append("|---|---|---|---|---|---|---|")
    o, b = summary[(case, "proposed")], summary[(case, "baseline")]
    for cat in CATS:
        if cat not in o and cat not in b:
            continue
        x, y = o.get(cat, {"cnt": 0, "cnt_sup": 0, "chk": 0, "chk_sup": 0, "nac": 0}), \
            b.get(cat, {"cnt": 0, "cnt_sup": 0, "chk": 0, "chk_sup": 0, "nac": 0})
        lines.append(f"| {cat} | {rate(x['cnt_sup'], x['cnt'])} | {rate(x['chk_sup'], x['chk'])} | {x['nac']} | "
                     f"{rate(y['cnt_sup'], y['cnt'])} | {rate(y['chk_sup'], y['chk'])} | {y['nac']} |")
    tot = lambda a, k: sum(v[k] for v in a.values())
    lines.append(f"| **all** | {rate(tot(o, 'cnt_sup'), tot(o, 'cnt'))} | {rate(tot(o, 'chk_sup'), tot(o, 'chk'))} | "
                 f"{tot(o, 'nac')} | {rate(tot(b, 'cnt_sup'), tot(b, 'cnt'))} | {rate(tot(b, 'chk_sup'), tot(b, 'chk'))} | "
                 f"{tot(b, 'nac')} |")
lines += ["", "## Was the cited paper shown to the judge?", "",
          f"score.py gives the claim judge at most {MAX_CONTEXT_PAPERS} papers: the papers cited by the sampled "
          "statements first (in sample order), then BM25 neighbours. When the sampled statements cite more than "
          f"{MAX_CONTEXT_PAPERS} distinct papers, the rest are cut, and the judge labels a claim about an unseen paper "
          "\"unsupported\" (\"not shown in the records\"). Rebuilt here with score.py's own `_claim_context`.", "",
          "| Case | Agent | Run | distinct papers cited by the sampled statements | papers shown | counted claims with every cited paper shown |",
          "|---|---|---|---|---|---|"]
for case, agent, lab_, n_cited, n_shown, ok, n in ctx_rows:
    lines.append(f"| {case} | {agent} | {lab_} | {n_cited} | {n_shown} | {ok} of {n} |")
lines += ["", "Counted claims split by whether every cited paper was shown (supported / counted):", "",
          "| Case | Agent | Section | cited shown | cited not (all) shown |", "|---|---|---|---|---|"]
for (case, agent), split in shown_split.items():
    for cat in CATS:
        y, nn = split.get((cat, True)), split.get((cat, False))
        if y or nn:
            f = lambda v: "—" if not v else f"{v[0]}/{v[1]}"
            lines.append(f"| {case} | {agent} | {cat} | {f(y)} | {f(nn)} |")
lines.append("\n## Every sampled claim in our six runs\n")
lines += out_runs
print("\n".join(lines))
