"""Our agent's cost per run by LangGraph node, against the baseline's mean (read-only, priced from usage events)."""
from collections import defaultdict

from _common import CASES, label, read, run_dirs
from harness.config import load_models
from harness.llm.pricing import row_cost, usage_rows
from harness.metrics.compare import batch_cost, run_ok

prices = load_models().get("prices_usd_per_mtok") or {}
out = ["# Cost per run by node (our agent) vs the baseline", "",
       "Read-only (no API calls): every agent usage event in trajectory.json priced with config/models.yaml; the judge "
       "at Batch prices, as in the cost target. Calls = model calls.", ""]
for case in CASES:
    base = [batch_cost(d, prices, run_ok(d)) for d in run_dirs(case, "baseline")]
    bmean = sum(base) / len(base)
    out += [f"\n## {case}: baseline ${bmean:.2f} per run (judge at Batch prices; mean of {len(base)})", ""]
    rows = defaultdict(dict)
    totals = {}
    for d in run_dirs(case, "proposed"):
        ev = read(d, "trajectory.json")
        totals[label(d)] = batch_cost(d, prices, run_ok(d))
        for e in ev:
            if e["type"] != "usage" or e.get("role") != "agent":
                continue
            price = prices.get(e.get("model"))
            c = row_cost(e, price) if price else 0.0
            r = rows[e.get("node") or "?"].setdefault(label(d), [0.0, 0, 0, 0])
            r[0] += c
            r[1] += 1
            r[2] += (e.get("input_tokens") or 0) + (e.get("cache_read_input_tokens") or 0) + (e.get("cache_creation_input_tokens") or 0)
            r[3] += e.get("output_tokens") or 0
    runs = sorted(totals)
    out.append("| node | " + " | ".join(f"{r}: $ (calls, output tokens)" for r in runs) + " |")
    out.append("|---|" + "---|" * len(runs))
    for node, v in sorted(rows.items(), key=lambda kv: -sum(x[0] for x in kv[1].values())):
        out.append(f"| {node} | " + " | ".join(
            f"{v[r][0]:.2f} ({v[r][1]}, {v[r][3]:,})" if r in v else "—" for r in runs) + " |")
    out.append("| **run total, judge at Batch prices** | " + " | ".join(
        f"**{totals[r]:.2f}** ({totals[r] / bmean:.2f}× the baseline)" for r in runs) + " |")
print("\n".join(out))
