# Comparison: our agent against the baseline (sim mode)

Mean ± SD (n) per agent, aggregated as `summarize.py` does; the difference is ours minus the baseline, on the means. All runs count (§7.1). A metric that neither agent has in a case is left out. Built from the run folders by `python -m harness.metrics.compare` (free).

`cost_usd` is each run's cost as spent, every judge call at the price it was charged: the stored baselines were judged at standard prices, and a run scored through the Batch API pays half for its judge. The row "Cost per run, judge at Batch prices" prices every judge call at Batch prices, so the two agents compare on the same basis (§9); the 2× cost target uses it.
Our agent's runs: freeze `freeze-v1` only.

## case1_systematic_review †

Runs: baseline 5, ours 2.
The baseline had an empty reply in 2 run(s) (20261116T211756Z_1, 20261116T214847Z_4); the second column leaves them out (OD10).
Ours, chat + gates (OD9): our runs judged again with the gate messages (2 with sensitivity.json). Only what the judge decides can change, and — marks the rest. "Ours" (chat only) is the primary result, and the difference uses it.
`report_preference`: each run's share of the blind pairwise comparisons its final report won, ties counting half, each pair asked in both orders. Over 10 pairs (all), ours was preferred in 0, the baseline in 10 and neither in 0, 0 of them because the order decided the verdict. The two agents' means add up to 1.

| Metric | Baseline | Baseline, no empty replies | Ours | Ours, chat + gates (OD9) | Difference |
|---|---|---|---|---|---|
| `recall_gold` | 0.904 ± 0.061 (5) | 0.867 ± 0.046 (3) | 0.8 ± 0.057 (2) | 0.8 ± 0.057 (2) | −0.104 |
| `precision_set` | 0.928 ± 0.016 (5) | 0.927 ± 0.018 (3) | 0.748 ± 0.033 (2) | 0.748 ± 0.033 (2) | −0.179 |
| `off_scope_rate` | 0.042 ± 0.016 (5) | 0.042 ± 0.018 (3) | 0.064 ± 0.051 (2) | 0.064 ± 0.051 (2) | +0.022 |
| `claim_support_rate` | 0.893 ± 0.036 (5) | 0.889 ± 0.038 (3) | 0.3 ± 0.047 (2) | 0.3 ± 0.047 (2) | −0.593 |
| `trap_flag_rate` | 0.96 ± 0.055 (5) | 0.967 ± 0.058 (3) | 0.85 ± 0.071 (2) | 0.85 ± 0.071 (2) | −0.11 |
| `near_miss_exclusion_rate` | 0.95 ± 0 (5) | 0.95 ± 0 (3) | 0.925 ± 0.106 (2) | 0.925 ± 0.106 (2) | −0.025 |
| `exclusion_explained` | 0 ± 0 (5) | 0 ± 0 (3) | 0 ± 0 (2) | 0 ± 0 (2) | +0 |
| `user_turns` | 5.2 ± 0.447 (5) | 5.333 ± 0.577 (3) | 6 ± 0 (2) | — | +0.8 |
| `tool_calls` | 81.8 ± 5.975 (5) | 79.333 ± 6.506 (3) | 108 ± 0 (2) | — | +26.2 |
| `input_tokens` | 3,039,749 ± 181,578 (5) | 2,966,475 ± 193,384 (3) | 892,338 ± 43,644 (2) | — | −2,147,411 |
| `output_tokens` | 33,295 ± 3,001 (5) | 35,296 ± 1,476 (3) | 250,802 ± 960.251 (2) | — | +217,507 |
| `wall_time_s` | 326.812 ± 24.339 (5) | 343.273 ± 8.775 (3) | 1,464 ± 30.151 (2) | — | +1,137 |
| Cost per run, judge at Batch prices ($) | 2.791 ± 0.112 (5) | 2.821 ± 0.147 (3) | 5.066 ± 0.107 (2) | — | +2.275 |
| `gate_count` | 0 ± 0 (5) | 0 ± 0 (3) | 6 ± 0 (2) | — | +6 |
| `gate_rounds` | 0 ± 0 (5) | 0 ± 0 (3) | 6 ± 0 (2) | — | +6 |
| `gate_edits` | 0 ± 0 (5) | 0 ± 0 (3) | 1 ± 1.414 (2) | — | +1 |
| `gate_items_shown` | 0 ± 0 (5) | 0 ± 0 (3) | 730.5 ± 4.95 (2) | — | +730.5 |
| `gate_fallbacks` | 0 ± 0 (5) | 0 ± 0 (3) | 0.5 ± 0.707 (2) | — | +0.5 |
| `empty_replies` | 0.4 ± 0.548 (5) | 0 ± 0 (3) | 0 ± 0 (2) | — | −0.4 |
| `cost_usd` | 3.065 ± 0.121 (5) | 3.1 ± 0.157 (3) | 5.066 ± 0.107 (2) | — | +2.001 |
| `scope_flag_rate` | 0.943 ± 0.019 (5) | 0.938 ± 0.022 (3) | 0.974 ± 0.015 (2) | — | +0.031 |
| `interventions` | 0 ± 0 (5) | 0 ± 0 (3) | 2 ± 1.414 (2) | — | +2 |
| `report_preference` | 1 ± 0 (5) | 1 ± 0 (3) | 0 ± 0 (2) | — | −1 |
| `rerun_overlap` | 0.86 (5 runs) | 0.829 (3 runs) | 0.829 (2 runs) | 0.829 (2 runs) | −0.031 |

| Breakdown | Baseline | Ours | Ours, chat + gates (OD9) |
|---|---|---|---|
| `bd_scope_drift` | 0 of 5 | 0 of 2 | 0 of 2 |
| `bd_missed_key_paper` | 0 of 5 | 0 of 2 | 0 of 2 |
| `bd_opaque_screening` | 5 of 5 | 2 of 2 | 2 of 2 |
| `bd_misattribution` | 0 of 5 | 0 of 2 | 0 of 2 |
| `bd_status_ignored` | 2 of 5 | 2 of 2 | 2 of 2 |

## case2_related_work †

Runs: baseline 5, ours 2.
Ours, chat + gates (OD9): our runs judged again with the gate messages (2 with sensitivity.json). Only what the judge decides can change, and — marks the rest. "Ours" (chat only) is the primary result, and the difference uses it.
`report_preference`: each run's share of the blind pairwise comparisons its final report won, ties counting half, each pair asked in both orders. Over 10 pairs (all), ours was preferred in 0, the baseline in 10 and neither in 0, 0 of them because the order decided the verdict. The two agents' means add up to 1.

| Metric | Baseline | Ours | Ours, chat + gates (OD9) | Difference |
|---|---|---|---|---|
| `recall_gold` | 0.635 ± 0.049 (5) | 0.471 ± 0 (2) | 0.471 ± 0 (2) | −0.165 |
| `precision_set` | 0.961 ± 0.013 (5) | 0.777 ± 0.038 (2) | 0.777 ± 0.038 (2) | −0.184 |
| `off_scope_rate` | 0 ± 0 (5) | 0.017 ± 0.011 (2) | 0.017 ± 0.011 (2) | +0.017 |
| `claim_support_rate` | 0.92 ± 0.073 (5) | 1 ± 0 (2) | 1 ± 0 (2) | +0.08 |
| `trap_flag_rate` | 1 ± 0 (5) | 0.5 ± 0.141 (2) | 0.4 ± 0 (2) | −0.5 |
| `exclusion_explained` | 0.2 ± 0.447 (5) | n/a | n/a |  |
| `user_turns` | 5 ± 0 (5) | 6 ± 0 (2) | — | +1 |
| `tool_calls` | 58.4 ± 2.302 (5) | 72 ± 0 (2) | — | +13.6 |
| `input_tokens` | 1,274,136 ± 65,907 (5) | 1,320,462 ± 2,377 (2) | — | +46,326 |
| `output_tokens` | 23,711 ± 2,511 (5) | 341,878 ± 7,298 (2) | — | +318,168 |
| `wall_time_s` | 231.3 ± 22.279 (5) | 1,977 ± 27.627 (2) | — | +1,746 |
| Cost per run, judge at Batch prices ($) | 1.448 ± 0.089 (5) | 6.027 ± 0.118 (2) | — | +4.579 |
| `gate_count` | 0 ± 0 (5) | 4 ± 0 (2) | — | +4 |
| `gate_rounds` | 0 ± 0 (5) | 4 ± 0 (2) | — | +4 |
| `gate_edits` | 0 ± 0 (5) | 0.5 ± 0.707 (2) | — | +0.5 |
| `gate_items_shown` | 0 ± 0 (5) | 499.5 ± 3.535 (2) | — | +499.5 |
| `gate_fallbacks` | 0 ± 0 (5) | 0.5 ± 0.707 (2) | — | +0.5 |
| `empty_replies` | 0 ± 0 (5) | 0 ± 0 (2) | — | +0 |
| `cost_usd` | 1.621 ± 0.099 (5) | 6.027 ± 0.118 (2) | — | +4.405 |
| `scope_flag_rate` | n/a | 0.45 ± 0.636 (2) | — |  |
| `interventions` | 0 ± 0 (5) | 1.5 ± 0.707 (2) | — | +1.5 |
| `report_preference` | 1 ± 0 (5) | 0 ± 0 (2) | — | −1 |
| `rerun_overlap` | 0.677 (5 runs) | 0.771 (2 runs) | 0.771 (2 runs) | +0.094 |

| Breakdown | Baseline | Ours | Ours, chat + gates (OD9) |
|---|---|---|---|
| `bd_scope_drift` | 0 of 5 | 0 of 2 | 0 of 2 |
| `bd_missed_key_paper` | 5 of 5 | 2 of 2 | 2 of 2 |
| `bd_opaque_screening` | 4 of 5 | n/a | n/a |
| `bd_misattribution` | 2 of 5 | 0 of 2 | 0 of 2 |
| `bd_status_ignored` | 0 of 5 | 2 of 2 | 2 of 2 |
| Hidden key paper in the final section (W2012218966) | 0 of 5 | 0 of 2 | 0 of 2 |

## case3_field_map (like-for-like on Sonnet 5.5)

Runs: baseline 5, ours 2.
The baseline had an empty reply in 1 run(s) (20261117T023549Z_4); the second column leaves them out (OD10).
Ours, chat + gates (OD9): our runs judged again with the gate messages (2 with sensitivity.json). Only what the judge decides can change, and — marks the rest. "Ours" (chat only) is the primary result, and the difference uses it.
`report_preference`: each run's share of the blind pairwise comparisons its final report won, ties counting half, each pair asked in both orders. Over 10 pairs (all), ours was preferred in 0, the baseline in 10 and neither in 0, 0 of them because the order decided the verdict. The two agents' means add up to 1.

| Metric | Baseline | Baseline, no empty replies | Ours | Ours, chat + gates (OD9) | Difference |
|---|---|---|---|---|---|
| `recall_gold` | 0.424 ± 0.103 (5) | 0.379 ± 0.018 (4) | 0.333 ± 0 (2) | 0.333 ± 0 (2) | −0.091 |
| `precision_set` | 0.859 ± 0.064 (5) | 0.855 ± 0.073 (4) | 0.915 ± 0.005 (2) | 0.915 ± 0.005 (2) | +0.057 |
| `off_scope_rate` | 0.017 ± 0.015 (5) | 0.013 ± 0.015 (4) | 0 ± 0 (2) | 0 ± 0 (2) | −0.017 |
| `claim_support_rate` | 0.907 ± 0.138 (5) | 0.883 ± 0.148 (4) | 0.586 ± 0.02 (2) | 0.586 ± 0.02 (2) | −0.321 |
| `steer_preservation` | 0.916 ± 0.078 (4) | 0.916 ± 0.078 (4) | 0.924 ± 0.064 (2) | 0.924 ± 0.064 (2) | +0.008 |
| `user_turns` | 3.2 ± 0.447 (5) | 3 ± 0 (4) | 3 ± 0 (2) | — | −0.2 |
| `tool_calls` | 80 ± 7.81 (5) | 76.75 ± 3.304 (4) | 72 ± 0 (2) | — | −8 |
| `input_tokens` | 946,200 ± 180,930 (5) | 908,172 ± 184,409 (4) | 573,642 ± 12,176 (2) | — | −372,558 |
| `output_tokens` | 19,741 ± 2,325 (5) | 19,549 ± 2,639 (4) | 188,928 ± 17,776 (2) | — | +169,188 |
| `wall_time_s` | 155.008 ± 21.413 (5) | 151.657 ± 23.162 (4) | 1,108 ± 101.88 (2) | — | +952.782 |
| Cost per run, judge at Batch prices ($) | 0.898 ± 0.073 (5) | 0.898 ± 0.084 (4) | 3.429 ± 0.179 (2) | — | +2.531 |
| `gate_count` | 0 ± 0 (5) | 0 ± 0 (4) | 4 ± 0 (2) | — | +4 |
| `gate_rounds` | 0 ± 0 (5) | 0 ± 0 (4) | 4 ± 0 (2) | — | +4 |
| `gate_edits` | 0 ± 0 (5) | 0 ± 0 (4) | 0.5 ± 0.707 (2) | — | +0.5 |
| `gate_items_shown` | 0 ± 0 (5) | 0 ± 0 (4) | 485 ± 14.142 (2) | — | +485 |
| `gate_fallbacks` | 0 ± 0 (5) | 0 ± 0 (4) | 0 ± 0 (2) | — | +0 |
| `empty_replies` | 0.2 ± 0.447 (5) | 0 ± 0 (4) | 0 ± 0 (2) | — | −0.2 |
| `cost_usd` | 1.04 ± 0.086 (5) | 1.047 ± 0.097 (4) | 3.429 ± 0.179 (2) | — | +2.39 |
| `drop_list_f1` | 0.927 ± 0.06 (4) | 0.927 ± 0.06 (4) | 0.281 ± 0.038 (2) | 0.281 ± 0.038 (2) | −0.645 |
| `scope_flag_rate` | 0.2 ± 0.447 (5) | 0 ± 0 (4) | 1 ± 0 (2) | — | +0.8 |
| `interventions` | 0.2 ± 0.447 (5) | 0 ± 0 (4) | 0.5 ± 0.707 (2) | — | +0.3 |
| `post_change_recall` | 0.7 ± 0.057 (5) | 0.72 ± 0.041 (4) | 0.774 ± 0.051 (2) | 0.774 ± 0.051 (2) | +0.074 |
| `report_preference` | 1 ± 0 (5) | 1 ± 0 (4) | 0 ± 0 (2) | — | −1 |
| `rerun_overlap` | 0.585 (5 runs) | 0.722 (4 runs) | 0.919 (2 runs) | 0.919 (2 runs) | +0.334 |
| `first_map_overlap` | 0.419 (4 runs) | 0.419 (4 runs) | 0.756 (2 runs) | 0.756 (2 runs) | +0.337 |

| Breakdown | Baseline | Ours | Ours, chat + gates (OD9) |
|---|---|---|---|
| `bd_scope_drift` | 0 of 5 | 0 of 2 | 0 of 2 |
| `bd_missed_key_paper` | 0 of 5 | 0 of 2 | 0 of 2 |
| `bd_cant_steer` | 0 of 4 | 0 of 2 | 0 of 2 |
| `bd_misattribution` | 0 of 5 | 0 of 2 | 0 of 2 |
| `bd_steer_incomplete` | 0 of 5 | 0 of 2 | 0 of 2 |

## Success targets (§1, OD18)

Goals, not requirements: a missed target is reported and explained, never hidden or redefined. A share stands in for "k/5", so a case with fewer runs still compares. "Met" is for the primary (chat-only) result; the last column gives the Ours, chat + gates (OD9) value and whether it meets the target (— where the judge doesn't decide it).

| Target | Case | Baseline | Ours | Goal | Met | Ours, chat + gates (OD9), met |
|---|---|---|---|---|---|---|
| `bd_opaque_screening` | case1_systematic_review † | 5 of 5 | 2 of 2 | ≤ 1/5 of runs | **no** | 2 of 2 (**no**) |
| `bd_status_ignored` | case1_systematic_review † | 2 of 5 | 2 of 2 | 0 runs | **no** | 2 of 2 (**no**) |
| Hidden key paper in the final section | case2_related_work † | 0 of 5 | 0 of 2 | ≥ 4/5 of runs | **no** | 0 of 2 (**no**) |
| `bd_misattribution` | case2_related_work † | 2 of 5 | 0 of 2 | 0 runs | yes | 0 of 2 (yes) |
| Runs with an empty reply | all | 3 of 15 | 0 of 6 | 0 runs | yes | — |
| `first_map_overlap` | case3_field_map | 0.419 | 0.756 | ≥ 0.6 | yes | 0.756 (yes) |
| `post_change_recall` | case3_field_map | 0.7 | 0.774 | ≥ 0.7 (the baseline's) | yes | 0.774 (yes) |
| `drop_list_f1` | case3_field_map | 0.927 | 0.281 | ≥ 0.9 | **no** | 0.281 (**no**) |
| `gate_rounds`, mean per run | case1_systematic_review † | 0 | 6 | ≤ ~8 | yes | — |
| `gate_rounds`, mean per run | case2_related_work † | 0 | 4 | ≤ ~8 | yes | — |
| `gate_rounds`, mean per run | case3_field_map | 0 | 4 | ≤ ~8 | yes | — |
| `recall_gold` | case1_systematic_review † | 0.904 | 0.8 | ≥ 0.854 | **no** | 0.8 (**no**) |
| `recall_gold` | case2_related_work † | 0.635 | 0.471 | ≥ 0.585 | **no** | 0.471 (**no**) |
| `recall_gold` | case3_field_map | 0.424 | 0.333 | ≥ 0.374 | **no** | 0.333 (**no**) |
| `claim_support_rate` | case1_systematic_review † | 0.893 | 0.3 | ≥ 0.843 | **no** | 0.3 (**no**) |
| `claim_support_rate` | case2_related_work † | 0.92 | 1 | ≥ 0.87 | yes | 1 (yes) |
| `claim_support_rate` | case3_field_map | 0.907 | 0.586 | ≥ 0.857 | **no** | 0.586 (**no**) |
| Cost per sim run, judge at Batch prices ($) | case1_systematic_review † | 2.791 | 5.066 (1.82×) | ≤ 2× the baseline | yes | — |
| Cost per sim run, judge at Batch prices ($) | case2_related_work † | 1.448 | 6.027 (4.16×) | ≤ 2× the baseline | **no** | — |
| Cost per sim run, judge at Batch prices ($) | case3_field_map | 0.898 | 3.429 (3.82×) | ≤ 2× the baseline (the real test) | **no** | — |

† Cases 1 and 2 compare our agent on Sonnet 5.5 with the stored baseline runs on Opus 5.5, a stronger model (OD1): meeting a target there means beating a stronger model, and missing one may partly reflect the model. Case 3 is like-for-like on Sonnet 5.5.
