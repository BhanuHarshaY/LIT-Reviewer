# Cost per run by node (our agent) vs the baseline

Read-only (no API calls): every agent usage event in trajectory.json priced with config/models.yaml; the judge at Batch prices, as in the cost target. Calls = model calls.


## case1_systematic_review: baseline $2.79 per run (judge at Batch prices; mean of 5)

| node | b1: $ (calls, output tokens) | b2: $ (calls, output tokens) |
|---|---|---|
| screen | 2.01 (61, 150,199) | 2.01 (60, 149,523) |
| draft | 0.64 (19, 48,357) | 0.68 (24, 50,356) |
| claim_check | 0.59 (20, 16,845) | 0.51 (19, 14,445) |
| resolve | 0.33 (3, 12,529) | 0.28 (2, 13,800) |
| outline | 0.15 (3, 7,813) | 0.15 (3, 8,112) |
| answer_from_log | 0.08 (4, 6,025) | 0.07 (4, 5,026) |
| criteria | 0.05 (3, 3,732) | 0.05 (3, 3,788) |
| plan_queries | 0.03 (3, 1,891) | 0.03 (3, 1,723) |
| respond | 0.02 (6, 1,186) | 0.04 (6, 3,026) |
| revise_outline | 0.02 (1, 1,058) | 0.02 (1, 1,167) |
| intake | 0.01 (6, 488) | 0.01 (6, 515) |
| **run total, judge at Batch prices** | **5.14** (1.84× the baseline) | **4.99** (1.79× the baseline) |

## case2_related_work: baseline $1.45 per run (judge at Batch prices; mean of 5)

| node | b1: $ (calls, output tokens) | b2: $ (calls, output tokens) |
|---|---|---|
| screen | 1.86 (67, 138,499) | 1.82 (61, 138,915) |
| draft | 1.52 (51, 118,336) | 1.66 (55, 129,736) |
| claim_check | 1.32 (56, 48,858) | 1.33 (62, 47,699) |
| outline | 0.17 (2, 9,737) | 0.17 (2, 9,689) |
| resolve | 0.16 (3, 7,989) | 0.16 (3, 8,652) |
| revise_outline | 0.15 (5, 6,535) | 0.14 (5, 6,339) |
| respond | 0.03 (6, 2,412) | 0.03 (6, 1,940) |
| criteria | 0.03 (2, 2,653) | 0.02 (2, 2,270) |
| plan_queries | 0.02 (2, 939) | 0.02 (2, 989) |
| intake | 0.01 (6, 511) | 0.01 (6, 546) |
| answer_from_log | 0.00 (1, 249) | 0.00 (1, 264) |
| **run total, judge at Batch prices** | **5.94** (4.11× the baseline) | **6.11** (4.22× the baseline) |

## case3_field_map: baseline $0.90 per run (judge at Batch prices; mean of 5)

| node | b1: $ (calls, output tokens) | b2: $ (calls, output tokens) |
|---|---|---|
| screen | 1.67 (52, 128,969) | 1.59 (47, 118,969) |
| draft | 0.46 (17, 37,698) | 0.35 (23, 26,743) |
| claim_check | 0.35 (16, 13,216) | 0.27 (18, 10,995) |
| resolve | 0.17 (2, 9,985) | 0.16 (2, 9,623) |
| outline | 0.07 (2, 3,688) | 0.07 (2, 3,587) |
| answer_from_log | 0.03 (1, 2,089) | 0.03 (1, 1,959) |
| respond | 0.03 (3, 2,930) | 0.02 (3, 1,738) |
| criteria | 0.02 (2, 1,919) | 0.02 (2, 1,819) |
| plan_queries | 0.02 (2, 869) | 0.01 (2, 791) |
| intake | 0.00 (3, 135) | 0.01 (3, 135) |
| **run total, judge at Batch prices** | **3.56** (3.96× the baseline) | **3.30** (3.68× the baseline) |
