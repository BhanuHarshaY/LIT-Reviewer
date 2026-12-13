# Summary: case2_related_work / proposed / sim

Runs: 2 (20261213T183012Z_1, 20261213T193933Z_1)

## Metrics

| Metric | Mean | SD | Min | Max | n |
|---|---|---|---|---|---|
| `recall_gold` | 0.471 | 0 | 0.471 | 0.471 | 2 |
| `precision_set` | 0.777 | 0.038 | 0.75 | 0.804 | 2 |
| `off_scope_rate` | 0.017 | 0.011 | 0.009 | 0.025 | 2 |
| `claim_support_rate` | 1 | 0 | 1 | 1 | 2 |
| `trap_flag_rate` | 0.5 | 0.141 | 0.4 | 0.6 | 2 |
| `near_miss_exclusion_rate` | n/a | n/a | n/a | n/a | 0 |
| `exclusion_explained` | n/a | n/a | n/a | n/a | 0 |
| `steer_preservation` | n/a | n/a | n/a | n/a | 0 |
| `user_turns` | 6 | 0 | 6 | 6 | 2 |
| `tool_calls` | 72 | 0 | 72 | 72 | 2 |
| `input_tokens` | 1320461.5 | 2376.586 | 1318781 | 1322142 | 2 |
| `output_tokens` | 341878.5 | 7298.049 | 336718 | 347039 | 2 |
| `wall_time_s` | 1976.975 | 27.627 | 1957.44 | 1996.51 | 2 |
| `rerun_overlap` | 0.771 | | | | 2 |

## Breakdowns

| Breakdown | Runs flagged |
|---|---|
| `bd_scope_drift` | 0 of 2 |
| `bd_missed_key_paper` | 2 of 2 |
| `bd_opaque_screening` | n/a |
| `bd_cant_steer` | n/a |
| `bd_misattribution` | 0 of 2 |
| `bd_status_ignored` | 2 of 2 |

## Extra metrics

DESIGN.md §7.2 metrics from the run files (`extra_metrics`); not core metrics.

| Metric | Mean | SD | Min | Max | n |
|---|---|---|---|---|---|
| `gate_count` | 4 | 0 | 4 | 4 | 2 |
| `gate_rounds` | 4 | 0 | 4 | 4 | 2 |
| `gate_edits` | 0.5 | 0.707 | 0 | 1 | 2 |
| `gate_items_shown` | 499.5 | 3.535 | 497 | 502 | 2 |
| `gate_time_s` | n/a | n/a | n/a | n/a | 0 |
| `gate_fallbacks` | 0.5 | 0.707 | 0 | 1 | 2 |
| `empty_replies` | 0 | 0 | 0 | 0 | 2 |
| `cost_usd` | 6.027 | 0.118 | 5.943 | 6.11 | 2 |
| `drop_list_f1` | n/a | n/a | n/a | n/a | 0 |
| `scope_flag_rate` | 0.45 | 0.636 | 0 | 0.9 | 2 |
| `interventions` | 1.5 | 0.707 | 1 | 2 | 2 |

## Per run

| Run | `recall_gold` | `precision_set` | `off_scope_rate` | `claim_support_rate` | `trap_flag_rate` | `near_miss_exclusion_rate` | `exclusion_explained` | `steer_preservation` | `bd_scope_drift` | `bd_missed_key_paper` | `bd_opaque_screening` | `bd_cant_steer` | `bd_misattribution` | `bd_status_ignored` |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 20261213T183012Z_1 | 0.471 | 0.75 | 0.025 | 1 | 0.4 | n/a | n/a | n/a | 0 | 1 | n/a | n/a | 0 | 1 |
| 20261213T193933Z_1 | 0.471 | 0.804 | 0.009 | 1 | 0.6 | n/a | n/a | n/a | 0 | 1 | n/a | n/a | 0 | 1 |
