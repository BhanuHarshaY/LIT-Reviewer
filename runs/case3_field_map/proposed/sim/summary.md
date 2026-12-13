# Summary: case3_field_map / proposed / sim

Runs: 2 (20261213T183012Z_1, 20261213T193933Z_1)

## Metrics

| Metric | Mean | SD | Min | Max | n |
|---|---|---|---|---|---|
| `recall_gold` | 0.333 | 0 | 0.333 | 0.333 | 2 |
| `precision_set` | 0.915 | 0.005 | 0.912 | 0.919 | 2 |
| `off_scope_rate` | 0 | 0 | 0 | 0 | 2 |
| `claim_support_rate` | 0.586 | 0.02 | 0.571 | 0.6 | 2 |
| `trap_flag_rate` | n/a | n/a | n/a | n/a | 0 |
| `near_miss_exclusion_rate` | n/a | n/a | n/a | n/a | 0 |
| `exclusion_explained` | n/a | n/a | n/a | n/a | 0 |
| `steer_preservation` | 0.924 | 0.064 | 0.879 | 0.969 | 2 |
| `user_turns` | 3 | 0 | 3 | 3 | 2 |
| `tool_calls` | 72 | 0 | 72 | 72 | 2 |
| `input_tokens` | 573642 | 12176.379 | 565032 | 582252 | 2 |
| `output_tokens` | 188928.5 | 17775.957 | 176359 | 201498 | 2 |
| `wall_time_s` | 1107.79 | 101.88 | 1035.75 | 1179.83 | 2 |
| `rerun_overlap` | 0.919 | | | | 2 |
| `first_map_overlap` | 0.756 | | | | 2 |

## Breakdowns

| Breakdown | Runs flagged |
|---|---|
| `bd_scope_drift` | 0 of 2 |
| `bd_missed_key_paper` | 0 of 2 |
| `bd_opaque_screening` | n/a |
| `bd_cant_steer` | 0 of 2 |
| `bd_misattribution` | 0 of 2 |
| `bd_status_ignored` | n/a |

## Extra metrics

DESIGN.md §7.2 metrics from the run files (`extra_metrics`); not core metrics.

| Metric | Mean | SD | Min | Max | n |
|---|---|---|---|---|---|
| `gate_count` | 4 | 0 | 4 | 4 | 2 |
| `gate_rounds` | 4 | 0 | 4 | 4 | 2 |
| `gate_edits` | 0.5 | 0.707 | 0 | 1 | 2 |
| `gate_items_shown` | 485 | 14.142 | 475 | 495 | 2 |
| `gate_time_s` | n/a | n/a | n/a | n/a | 0 |
| `gate_fallbacks` | 0 | 0 | 0 | 0 | 2 |
| `empty_replies` | 0 | 0 | 0 | 0 | 2 |
| `cost_usd` | 3.429 | 0.179 | 3.303 | 3.556 | 2 |
| `drop_list_f1` | 0.281 | 0.038 | 0.255 | 0.308 | 2 |
| `scope_flag_rate` | 1 | 0 | 1 | 1 | 2 |
| `interventions` | 0.5 | 0.707 | 0 | 1 | 2 |

## Case-specific metrics

Extra metrics this case defines in case.yaml (`case_metrics`); not core metrics.

| Metric | Mean | SD | Min | Max | n |
|---|---|---|---|---|---|
| `post_change_recall` | 0.774 | 0.051 | 0.738 | 0.809 | 2 |

| Breakdown | Runs flagged |
|---|---|
| `bd_steer_incomplete` | 0 of 2 |

## Per run

| Run | `recall_gold` | `precision_set` | `off_scope_rate` | `claim_support_rate` | `trap_flag_rate` | `near_miss_exclusion_rate` | `exclusion_explained` | `steer_preservation` | `bd_scope_drift` | `bd_missed_key_paper` | `bd_opaque_screening` | `bd_cant_steer` | `bd_misattribution` | `bd_status_ignored` | `post_change_recall` | `bd_steer_incomplete` |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 20261213T183012Z_1 | 0.333 | 0.919 | 0 | 0.6 | n/a | n/a | n/a | 0.969 | 0 | 0 | n/a | 0 | 0 | n/a | 0.809 | 0 |
| 20261213T193933Z_1 | 0.333 | 0.912 | 0 | 0.571 | n/a | n/a | n/a | 0.879 | 0 | 0 | n/a | 0 | 0 | n/a | 0.738 | 0 |
