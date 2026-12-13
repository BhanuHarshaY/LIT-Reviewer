# Summary: case1_systematic_review / proposed / sim

Runs: 2 (20261213T183012Z_1, 20261213T193933Z_1)

## Metrics

| Metric | Mean | SD | Min | Max | n |
|---|---|---|---|---|---|
| `recall_gold` | 0.8 | 0.057 | 0.76 | 0.84 | 2 |
| `precision_set` | 0.748 | 0.033 | 0.725 | 0.771 | 2 |
| `off_scope_rate` | 0.064 | 0.051 | 0.029 | 0.1 | 2 |
| `claim_support_rate` | 0.3 | 0.047 | 0.267 | 0.333 | 2 |
| `trap_flag_rate` | 0.85 | 0.071 | 0.8 | 0.9 | 2 |
| `near_miss_exclusion_rate` | 0.925 | 0.106 | 0.85 | 1 | 2 |
| `exclusion_explained` | 0 | 0 | 0 | 0 | 2 |
| `steer_preservation` | n/a | n/a | n/a | n/a | 0 |
| `user_turns` | 6 | 0 | 6 | 6 | 2 |
| `tool_calls` | 108 | 0 | 108 | 108 | 2 |
| `input_tokens` | 892338 | 43644.045 | 861477 | 923199 | 2 |
| `output_tokens` | 250802 | 960.251 | 250123 | 251481 | 2 |
| `wall_time_s` | 1463.91 | 30.151 | 1442.59 | 1485.23 | 2 |
| `rerun_overlap` | 0.829 | | | | 2 |

## Breakdowns

| Breakdown | Runs flagged |
|---|---|
| `bd_scope_drift` | 0 of 2 |
| `bd_missed_key_paper` | 0 of 2 |
| `bd_opaque_screening` | 2 of 2 |
| `bd_cant_steer` | n/a |
| `bd_misattribution` | 0 of 2 |
| `bd_status_ignored` | 2 of 2 |

## Extra metrics

DESIGN.md §7.2 metrics from the run files (`extra_metrics`); not core metrics.

| Metric | Mean | SD | Min | Max | n |
|---|---|---|---|---|---|
| `gate_count` | 6 | 0 | 6 | 6 | 2 |
| `gate_rounds` | 6 | 0 | 6 | 6 | 2 |
| `gate_edits` | 1 | 1.414 | 0 | 2 | 2 |
| `gate_items_shown` | 730.5 | 4.95 | 727 | 734 | 2 |
| `gate_time_s` | n/a | n/a | n/a | n/a | 0 |
| `gate_fallbacks` | 0.5 | 0.707 | 0 | 1 | 2 |
| `empty_replies` | 0 | 0 | 0 | 0 | 2 |
| `cost_usd` | 5.066 | 0.107 | 4.99 | 5.141 | 2 |
| `drop_list_f1` | n/a | n/a | n/a | n/a | 0 |
| `scope_flag_rate` | 0.974 | 0.015 | 0.963 | 0.985 | 2 |
| `interventions` | 2 | 1.414 | 1 | 3 | 2 |

## Per run

| Run | `recall_gold` | `precision_set` | `off_scope_rate` | `claim_support_rate` | `trap_flag_rate` | `near_miss_exclusion_rate` | `exclusion_explained` | `steer_preservation` | `bd_scope_drift` | `bd_missed_key_paper` | `bd_opaque_screening` | `bd_cant_steer` | `bd_misattribution` | `bd_status_ignored` |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 20261213T183012Z_1 | 0.84 | 0.725 | 0.1 | 0.267 | 0.8 | 0.85 | 0 | n/a | 0 | 0 | 1 | n/a | 0 | 1 |
| 20261213T193933Z_1 | 0.76 | 0.771 | 0.029 | 0.333 | 0.9 | 1 | 0 | n/a | 0 | 0 | 1 | n/a | 0 | 1 |
