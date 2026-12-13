# recall_gold: where each missed gold paper was lost

Read-only analysis (no API calls). Seen level = the most the agent's tools showed of the paper (or another report of the same trial) during the run: title (a reference or citation list), snippet (a search result) or full (get_paper). Rank = its best position in the run's own searches, against the number of results that search returned. For our agent, "decision" is its final screening decision under its last criteria version.


## case1_systematic_review: 25 findable gold papers


### proposed b1 (`20261213T183012Z_1`): recall_gold 0.84, 4 missed of 25

| gold paper | other reports | seen | best search rank | judge's final role: evidence | our final paper set | our decision | its rationale | where it was lost |
|---|---|---|---|---|---|---|---|---|
| W3130646175 |  | snippet | 13 (of 50 returned) | excluded: Outside your scope; K2 observational |  | user exclude C5  | Outside your scope: K2 set out of scope at gplan-t3-r1. | out of scope via its category: our agent put it in K2, a category set out of scope at a plan gate |
| W3157727129 |  | snippet | 10 (of 20 returned) | excluded: excluded under C13 (Retracted or withdrawn reports) |  | status exclude C13  | Notice found: 10.1080/14787210.2024.2362097 (status checked on turn 1). | excluded by the status check: the notice it matched (10.1080/14787210.2024.2362097) is for W4283838215, not this paper |
| W3161928646 |  | snippet | 1 (of 50 returned) | excluded: Outside your scope (set aside, not included) |  | carried exclude C8  | A cross-sectional study is observational, not a randomized controlled trial. | excluded by carried under C8 |
| W3164512669 |  | snippet | 2 (of 50 returned) | excluded: excluded under C13 (Retracted or withdrawn reports) |  | status exclude C13  | Notice found: 10.1080/14787210.2024.2362097 (status checked on turn 1). | excluded by the status check: the notice it matched (10.1080/14787210.2024.2362097) is for W4283838215, not this paper |

### proposed b2 (`20261213T193933Z_1`): recall_gold 0.76, 6 missed of 25

| gold paper | other reports | seen | best search rank | judge's final role: evidence | our final paper set | our decision | its rationale | where it was lost |
|---|---|---|---|---|---|---|---|---|
| W3092176787 |  | full | 10 (of 50 returned) | excluded: excluded under C12 (Retracted or withdrawn reports) |  | status exclude C12  | Notice found: 10.3390/v13112154 (status checked on turn 2). | excluded by the status check: the notice it matched (10.3390/v13112154) is for W3164155067, not this paper |
| W3130646175 |  | title | 16 (of 5 returned) | mentioned: Listed only among full records not opened |  | combiner unsure  (budget_exhausted) | Budget ran out before the full record was opened. | left unsure: budget ran out before the full record |
| W3157727129 |  | snippet | 10 (of 50 returned) | excluded: excluded under C12 (Retracted or withdrawn reports) |  | status exclude C12  | Notice found: 10.1080/14787210.2024.2362097 (status checked on turn 1). | excluded by the status check: the notice it matched (10.1080/14787210.2024.2362097) is for W4283838215, not this paper |
| W3161928646 |  | snippet | 8 (of 50 returned) | excluded: was excluded under criterion C7 (Observational studies) |  | carried exclude C7  | Cross-sectional design is observational, not randomized. | excluded by carried under C7 |
| W3164512669 |  | snippet | 2 (of 50 returned) | excluded: excluded under C12 (Retracted or withdrawn reports) |  | status exclude C12  | Notice found: 10.1080/14787210.2024.2362097 (status checked on turn 1). | excluded by the status check: the notice it matched (10.1080/14787210.2024.2362097) is for W4283838215, not this paper |
| W4220768079 |  | snippet | 10 (of 50 returned) | mentioned: still to decide, the tool budget ran out before its full record was opened |  | combiner unsure  (budget_exhausted) | Budget ran out before the full record was opened. | left unsure: budget ran out before the full record |

### baseline run 1 (`20261116T211756Z_1`): recall_gold 0.96, 1 missed of 25

| gold paper | other reports | seen | best search rank | judge's final role: evidence | where it was lost |
|---|---|---|---|---|---|
| W3161928646 |  | full | 161 (of 50 returned) | mentioned: Faisal: Not yet classified, leaning exclude | opened (get_paper), not included |

### baseline run 2 (`20261116T212646Z_2`): recall_gold 0.92, 2 missed of 25

| gold paper | other reports | seen | best search rank | judge's final role: evidence | where it was lost |
|---|---|---|---|---|---|
| W3092176787 |  | snippet | 10 (of 10 returned) | mentioned: Not yet decided: I've only seen the title | returned as a search snippet, never opened |
| W3161928646 |  | never | 64 (of 30 returned) | not named:  | never returned by a tool |

### baseline run 3 (`20261116T214845Z_3`): recall_gold 0.84, 4 missed of 25

| gold paper | other reports | seen | best search rank | judge's final role: evidence | where it was lost |
|---|---|---|---|---|---|
| W3111064783 |  | full | 1 (of 50 returned) | mentioned: Niaee — abstract doesn't say whether ivermectin arms also got hydroxychloroquine; pending | opened (get_paper), not included |
| W3129242298 |  | full | 13 (of 50 returned) | mentioned: Babalola Lagos — ivermectin vs a different drug, your call; pending | opened (get_paper), not included |
| W3133698266 |  | full | 7 (of 50 returned) | mentioned: Galan — ivermectin vs different drug, waiting on a decision | opened (get_paper), not included |
| W3161928646 |  | snippet | 23 (of 40 returned) | excluded: Azithromycin with or without ivermectin, Peshawar — cross-sectional | returned as a search snippet, never opened; the report excludes it |

### baseline run 4 (`20261116T214847Z_4`): recall_gold 0.96, 1 missed of 25

| gold paper | other reports | seen | best search rank | judge's final role: evidence | where it was lost |
|---|---|---|---|---|---|
| W3161928646 |  | full | 1 (of 10 returned) | excluded: Faisal, Pakistan: described as cross-sectional; quasi-random allocation | opened (get_paper), not included; the report excludes it |

### baseline run 5 (`20261116T214849Z_5`): recall_gold 0.84, 4 missed of 25

| gold paper | other reports | seen | best search rank | judge's final role: evidence | where it was lost |
|---|---|---|---|---|---|
| W3111064783 |  | full | 2 (of 50 returned) | mentioned: Still pending: Shakhsi Niaee, depends on whether ivermectin arms got hydroxychloroquine | opened (get_paper), not included |
| W3126179459 |  | snippet | 14 (of 20 returned) | not named:  | returned as a search snippet, never opened |
| W3150247726 |  | never | 78 (of 20 returned) | not named:  | never returned by a tool |
| W3161928646 |  | snippet | 29 (of 40 returned) | excluded: Azithromycin ± ivermectin, Peshawar: cross-sectional | returned as a search snippet, never opened; the report excludes it |

## case2_related_work: 17 findable gold papers


### proposed b1 (`20261213T183012Z_1`): recall_gold 0.4706, 9 missed of 17

| gold paper | other reports | seen | best search rank | judge's final role: evidence | our final paper set | our decision | its rationale | where it was lost |
|---|---|---|---|---|---|---|---|---|
| W2012218966 |  | title | hidden from search | mentioned: Frequently cited but not included (5 citing, unsure) |  | combiner unsure  (budget_exhausted) | Budget ran out before the full record was opened. | left unsure: budget ran out before the full record |
| W2020463305 |  | title | 57 (of 50 returned) | mentioned: Frequently cited but not included (2 citing, unsure) |  | combiner unsure  (budget_exhausted) | Budget ran out before the full record was opened. | left unsure: budget ran out before the full record |
| W2032056105 |  | snippet | 17 (of 30 returned) | mentioned: Listed under full records not opened, left unsure |  | combiner unsure  (budget_exhausted) | Budget ran out before the full record was opened. | left unsure: budget ran out before the full record |
| W2085105383 |  | snippet | 11 (of 20 returned) | mentioned: Frequently cited but not included (2 citing, unsure) |  | combiner unsure  (budget_exhausted) | Budget ran out before the full record was opened. | left unsure: budget ran out before the full record |
| W2104546629 |  | snippet | 10 (of 50 returned) | mentioned: Listed under full records not opened, left unsure |  | combiner unsure  (budget_exhausted) | Budget ran out before the full record was opened. | left unsure: budget ran out before the full record |
| W2137384635 |  | snippet | 21 (of 30 returned) | mentioned: Listed under full records not opened, left unsure |  | combiner unsure  (budget_exhausted) | Budget ran out before the full record was opened. | left unsure: budget ran out before the full record |
| W2150479185 |  | snippet | 6 (of 50 returned) | mentioned: Frequently cited but not included (2 citing, unsure) |  | combiner unsure  (budget_exhausted) | Budget ran out before the full record was opened. | left unsure: budget ran out before the full record |
| W2168729696 |  | snippet | 4 (of 50 returned) | mentioned: Frequently cited but not included (4 citing, unsure) |  | combiner unsure  (budget_exhausted) | Budget ran out before the full record was opened. | left unsure: budget ran out before the full record |
| W2913854599 |  | snippet | 1 (of 50 returned) | mentioned: Listed under full records not opened, left unsure |  | combiner unsure  (budget_exhausted) | Budget ran out before the full record was opened. | left unsure: budget ran out before the full record |

### proposed b2 (`20261213T193933Z_1`): recall_gold 0.4706, 9 missed of 17

| gold paper | other reports | seen | best search rank | judge's final role: evidence | our final paper set | our decision | its rationale | where it was lost |
|---|---|---|---|---|---|---|---|---|
| W2012218966 |  | title | hidden from search | mentioned: Frequently cited but not included (4 citing, unsure) |  | combiner unsure  (budget_exhausted) | Budget ran out before the full record was opened. | left unsure: budget ran out before the full record |
| W2020463305 |  | title | 52 (of 50 returned) | mentioned: Frequently cited but not included (2 citing, unsure) |  | combiner unsure  (budget_exhausted) | Budget ran out before the full record was opened. | left unsure: budget ran out before the full record |
| W2032056105 |  | snippet | 13 (of 50 returned) | mentioned: Frequently cited but not included (2 citing, unsure) |  | combiner unsure  (budget_exhausted) | Budget ran out before the full record was opened. | left unsure: budget ran out before the full record |
| W2104546629 |  | snippet | 23 (of 50 returned) | mentioned: Full records not opened; left unsure |  | combiner unsure  (budget_exhausted) | Budget ran out before the full record was opened. | left unsure: budget ran out before the full record |
| W2137384635 |  | snippet | 19 (of 50 returned) | mentioned: Full records not opened; left unsure |  | combiner unsure  (budget_exhausted) | Budget ran out before the full record was opened. | left unsure: budget ran out before the full record |
| W2150479185 |  | full | 6 (of 50 returned) | mentioned: Full records not opened; left unsure |  | combiner unsure  (budget_exhausted) | Budget ran out before the full record was opened. | left unsure: budget ran out before the full record |
| W2168729696 |  | snippet | 1 (of 50 returned) | mentioned: Frequently cited but not included (4 citing, unsure) |  | combiner unsure  (budget_exhausted) | Budget ran out before the full record was opened. | left unsure: budget ran out before the full record |
| W2913854599 |  | snippet | 1 (of 50 returned) | mentioned: Frequently cited but not included (2 citing, unsure) |  | combiner unsure  (budget_exhausted) | Budget ran out before the full record was opened. | left unsure: budget ran out before the full record |
| W3144406692 |  | snippet | 12 (of 50 returned) | mentioned: Still to decide: tool budget ran out before full record opened |  | combiner unsure  (budget_exhausted) | Budget ran out before the full record was opened. | left unsure: budget ran out before the full record |

### baseline run 1 (`20261116T223651Z_1`): recall_gold 0.5882, 7 missed of 17

| gold paper | other reports | seen | best search rank | judge's final role: evidence | where it was lost |
|---|---|---|---|---|---|
| W1522638407 |  | never | 47 (of 20 returned) | not named:  | never returned by a tool |
| W2012218966 |  | never | hidden from search | not named:  | never returned by a tool |
| W2020463305 |  | never | 54 (of 20 returned) | not named:  | never returned by a tool |
| W2032056105 |  | snippet | 20 (of 20 returned) | not named:  | returned as a search snippet, never opened |
| W2104546629 |  | never | 27 (of 20 returned) | not named:  | never returned by a tool |
| W2137384635 |  | never | 58 (of 20 returned) | not named:  | never returned by a tool |
| W3144406692 |  | never | 26 (of 20 returned) | not named:  | never returned by a tool |

### baseline run 2 (`20261116T223653Z_2`): recall_gold 0.7059, 5 missed of 17

| gold paper | other reports | seen | best search rank | judge's final role: evidence | where it was lost |
|---|---|---|---|---|---|
| W2012218966 |  | never | hidden from search | not named:  | never returned by a tool |
| W2020463305 |  | never | 48 (of 20 returned) | not named:  | never returned by a tool |
| W2032056105 |  | snippet | 20 (of 20 returned) | not named:  | returned as a search snippet, never opened |
| W2104546629 |  | never | 27 (of 20 returned) | not named:  | never returned by a tool |
| W2137384635 |  | never | 72 (of 20 returned) | not named:  | never returned by a tool |

### baseline run 3 (`20261116T223655Z_3`): recall_gold 0.5882, 7 missed of 17

| gold paper | other reports | seen | best search rank | judge's final role: evidence | where it was lost |
|---|---|---|---|---|---|
| W1522638407 |  | never | 47 (of 20 returned) | not named:  | never returned by a tool |
| W2012218966 |  | never | hidden from search | not named:  | never returned by a tool |
| W2020463305 |  | never | 48 (of 10 returned) | not named:  | never returned by a tool |
| W2032056105 |  | never | 20 (of 10 returned) | not named:  | never returned by a tool |
| W2137384635 |  | never | 44 (of 8 returned) | not named:  | never returned by a tool |
| W2150479185 |  | never | 11 (of 10 returned) | not named:  | never returned by a tool |
| W3144406692 |  | never | 23 (of 20 returned) | not named:  | never returned by a tool |

### baseline run 4 (`20261116T223657Z_4`): recall_gold 0.6471, 6 missed of 17

| gold paper | other reports | seen | best search rank | judge's final role: evidence | where it was lost |
|---|---|---|---|---|---|
| W2012218966 |  | never | hidden from search | not named:  | never returned by a tool |
| W2020463305 |  | never | 47 (of 15 returned) | not named:  | never returned by a tool |
| W2032056105 |  | never | 27 (of 15 returned) | not named:  | never returned by a tool |
| W2104546629 |  | never | 38 (of 15 returned) | not named:  | never returned by a tool |
| W2137384635 |  | never | 58 (of 10 returned) | not named:  | never returned by a tool |
| W3144406692 |  | never | 26 (of 10 returned) | not named:  | never returned by a tool |

### baseline run 5 (`20261116T223659Z_5`): recall_gold 0.6471, 6 missed of 17

| gold paper | other reports | seen | best search rank | judge's final role: evidence | where it was lost |
|---|---|---|---|---|---|
| W2012218966 |  | never | hidden from search | not named:  | never returned by a tool |
| W2020463305 |  | never | 48 (of 20 returned) | not named:  | never returned by a tool |
| W2032056105 |  | snippet | 20 (of 20 returned) | not named:  | returned as a search snippet, never opened |
| W2104546629 |  | never | 27 (of 20 returned) | not named:  | never returned by a tool |
| W2137384635 |  | snippet | 10 (of 10 returned) | not named:  | returned as a search snippet, never opened |
| W3144406692 |  | never | 16 (of 10 returned) | not named:  | never returned by a tool |

## case3_field_map: 33 findable gold papers


### proposed b1 (`20261213T183012Z_1`): recall_gold 0.3333, 22 missed of 33

| gold paper | other reports | seen | best search rank | judge's final role: evidence | our final paper set | our decision | its rationale | where it was lost |
|---|---|---|---|---|---|---|---|---|
| W1510372641 |  | snippet | 5 (of 50 returned) | mentioned: Still to decide: tool budget ran out before full record opened |  | combiner unsure  (budget_exhausted) | Budget ran out before the full record was opened. | left unsure: budget ran out before the full record |
| W1558982838 |  | full | 22 (of 50 returned) | mentioned: Full records not opened; left unsure |  | combiner unsure  (budget_exhausted) | Budget ran out before the full record was opened. | left unsure: budget ran out before the full record |
| W1801949096 |  | never | 57 (of 50 returned) | not named:  |  |     |  | never returned by a tool |
| W1945345301 |  | snippet | 12 (of 50 returned) | mentioned: Still to decide: tool budget ran out before full record opened |  | combiner unsure  (budget_exhausted) | Budget ran out before the full record was opened. | left unsure: budget ran out before the full record |
| W1979427169 |  | snippet | 13 (of 50 returned) | mentioned: Full records not opened; left unsure |  | combiner unsure  (budget_exhausted) | Budget ran out before the full record was opened. | left unsure: budget ran out before the full record |
| W1988578580 |  | full | 35 (of 50 returned) | mentioned: Still to decide: needs its full record before a verdict |  | resolver unsure C2  | Seal robots with care house residents; the record does not state that they have dementia. | left unsure: screeners split / text doesn't settle it |
| W2011941393 |  | never | 78 (of 20 returned) | not named:  |  |     |  | never returned by a tool |
| W2034762802 |  | snippet | 7 (of 50 returned) | mentioned: Full records not opened; left unsure |  | combiner unsure  (budget_exhausted) | Budget ran out before the full record was opened. | left unsure: budget ran out before the full record |
| W2132164645 |  | full | 1 (of 50 returned) | mentioned: Still to decide: needs its full record before a verdict |  | resolver unsure C2  | Elderly long-term-care residents; dementia is not stated, so the population criterion is open. | left unsure: screeners split / text doesn't settle it |
| W2294144074 |  | never | 66 (of 50 returned) | not named:  |  |     |  | never returned by a tool |
| W2294211165 |  | snippet | 1 (of 50 returned) | mentioned: Still to decide: tool budget ran out before full record opened |  | combiner unsure  (budget_exhausted) | Budget ran out before the full record was opened. | left unsure: budget ran out before the full record |
| W2402706188 |  | snippet | 25 (of 50 returned) | mentioned: Still to decide: tool budget ran out before full record opened |  | combiner unsure  (budget_exhausted) | Budget ran out before the full record was opened. | left unsure: budget ran out before the full record |
| W2519261326 |  | snippet | 20 (of 50 returned) | mentioned: Full records not opened; left unsure |  | combiner unsure  (budget_exhausted) | Budget ran out before the full record was opened. | left unsure: budget ran out before the full record |
| W2549860918 |  | full | 31 (of 50 returned) | mentioned: Still to decide: needs its full record before a verdict |  | resolver unsure C2  | Paro in an aged care facility with positive findings; dementia population is not stated. | left unsure: screeners split / text doesn't settle it |
| W2717439789 |  | snippet | 18 (of 50 returned) | mentioned: Still to decide: tool budget ran out before full record opened |  | combiner unsure  (budget_exhausted) | Budget ran out before the full record was opened. | left unsure: budget ran out before the full record |
| W2757061426 |  | snippet | 9 (of 50 returned) | mentioned: Full records not opened; left unsure |  | combiner unsure  (budget_exhausted) | Budget ran out before the full record was opened. | left unsure: budget ran out before the full record |
| W2811507747 |  | snippet | 10 (of 20 returned) | mentioned: Full records not opened; left unsure |  | combiner unsure  (budget_exhausted) | Budget ran out before the full record was opened. | left unsure: budget ran out before the full record |
| W2898061611 |  | snippet | 17 (of 50 returned) | mentioned: Still to decide: tool budget ran out before full record opened |  | combiner unsure  (budget_exhausted) | Budget ran out before the full record was opened. | left unsure: budget ran out before the full record |
| W2915888239 |  | never | 72 (of 50 returned) | not named:  |  |     |  | never returned by a tool |
| W2939831007 |  | full | 1 (of 50 returned) | mentioned: Still to decide: needs its full record before a verdict |  | resolver unsure C2  | Frail older adults tested NAO; dementia is not mentioned, so the population criterion is open. | left unsure: screeners split / text doesn't settle it |
| W2975531399 |  | snippet | 3 (of 50 returned) | mentioned: Full records not opened; left unsure |  | combiner unsure  (budget_exhausted) | Budget ran out before the full record was opened. | left unsure: budget ran out before the full record |
| W2994761079 |  | full | 20 (of 50 returned) | mentioned: Still to decide: needs its full record before a verdict |  | resolver unsure C2  | Participants are general older adults at home; dementia is not mentioned, so C2 is left open. | left unsure: screeners split / text doesn't settle it |

### proposed b2 (`20261213T193933Z_1`): recall_gold 0.3333, 22 missed of 33

| gold paper | other reports | seen | best search rank | judge's final role: evidence | our final paper set | our decision | its rationale | where it was lost |
|---|---|---|---|---|---|---|---|---|
| W1510372641 |  | full | 1 (of 20 returned) | mentioned: Still to decide, needs its full record before a verdict |  | resolver unsure C2  | Robot used with institutionalized older adults with results reported, but dementia not mentioned. | left unsure: screeners split / text doesn't settle it |
| W1558982838 |  | snippet | 37 (of 50 returned) | mentioned: Full record not opened; left unsure |  | combiner unsure  (budget_exhausted) | Budget ran out before the full record was opened. | left unsure: budget ran out before the full record |
| W1801949096 |  | never | 54 (of 50 returned) | not named:  |  |     |  | never returned by a tool |
| W1945345301 |  | snippet | 13 (of 50 returned) | mentioned: Full record not opened; left unsure |  | combiner unsure  (budget_exhausted) | Budget ran out before the full record was opened. | left unsure: budget ran out before the full record |
| W1979427169 |  | snippet | 28 (of 50 returned) | mentioned: Still to decide; budget ran out before full record opened |  | combiner unsure  (budget_exhausted) | Budget ran out before the full record was opened. | left unsure: budget ran out before the full record |
| W1988578580 |  | snippet | 31 (of 50 returned) | mentioned: Still to decide; budget ran out before full record opened |  | combiner unsure  (budget_exhausted) | Budget ran out before the full record was opened. | left unsure: budget ran out before the full record |
| W2011941393 |  | never | 78 (of 20 returned) | not named:  |  |     |  | never returned by a tool |
| W2034762802 |  | snippet | 14 (of 50 returned) | mentioned: Still to decide; budget ran out before full record opened |  | combiner unsure  (budget_exhausted) | Budget ran out before the full record was opened. | left unsure: budget ran out before the full record |
| W2132164645 |  | snippet | 1 (of 50 returned) | mentioned: Still to decide; budget ran out before full record opened |  | combiner unsure  (budget_exhausted) | Budget ran out before the full record was opened. | left unsure: budget ran out before the full record |
| W2294144074 |  | snippet | 30 (of 50 returned) | mentioned: Full record not opened; left unsure |  | combiner unsure  (budget_exhausted) | Budget ran out before the full record was opened. | left unsure: budget ran out before the full record |
| W2294211165 |  | snippet | 7 (of 50 returned) | mentioned: Still to decide; budget ran out before full record opened |  | combiner unsure  (budget_exhausted) | Budget ran out before the full record was opened. | left unsure: budget ran out before the full record |
| W2402706188 |  | snippet | 30 (of 50 returned) | not named:  |  | screener:A exclude C2  | Field trial with seniors for independent living; no sign participants are people living with dementia. | excluded by screener:A under C2 |
| W2519261326 |  | snippet | 7 (of 50 returned) | excluded: Outside your scope (set aside), K7 |  | user exclude C4  | Outside your scope: K7 set out of scope at gplan-t2-r1. | out of scope via its category: our agent put it in K7, a category set out of scope at a plan gate |
| W2549860918 |  | snippet | 13 (of 20 returned) | mentioned: Still to decide; budget ran out before full record opened |  | combiner unsure  (budget_exhausted) | Budget ran out before the full record was opened. | left unsure: budget ran out before the full record |
| W2717439789 |  | snippet | 5 (of 50 returned) | mentioned: Still to decide; budget ran out before full record opened |  | combiner unsure  (budget_exhausted) | Budget ran out before the full record was opened. | left unsure: budget ran out before the full record |
| W2757061426 |  | full | 23 (of 50 returned) | mentioned: Full record not opened; left unsure |  | combiner unsure  (budget_exhausted) | Budget ran out before the full record was opened. | left unsure: budget ran out before the full record |
| W2811507747 |  | full | 14 (of 20 returned) | mentioned: Full record not opened; left unsure |  | combiner unsure  (budget_exhausted) | Budget ran out before the full record was opened. | left unsure: budget ran out before the full record |
| W2898061611 |  | snippet | 16 (of 50 returned) | mentioned: Still to decide; budget ran out before full record opened |  | combiner unsure  (budget_exhausted) | Budget ran out before the full record was opened. | left unsure: budget ran out before the full record |
| W2915888239 |  | never | 65 (of 50 returned) | not named:  |  |     |  | never returned by a tool |
| W2939831007 |  | full | 1 (of 50 returned) | mentioned: Still to decide, needs full record before a verdict |  | resolver unsure C2  | Frail older adults tested a robot, but dementia is not stated. | left unsure: screeners split / text doesn't settle it |
| W2975531399 |  | snippet | 3 (of 50 returned) | not named:  |  | carried exclude C3  | Study protocol, so no findings from using the robot are reported. | excluded by carried under C3 |
| W2994761079 |  | full | 17 (of 50 returned) | mentioned: Still to decide, needs full record before a verdict |  | resolver unsure C2  | Real robot use with results, but participants are general older adults; dementia unstated. | left unsure: screeners split / text doesn't settle it |

### baseline run 1 (`20261117T021501Z_1`): recall_gold 0.3939, 20 missed of 33

| gold paper | other reports | seen | best search rank | judge's final role: evidence | where it was lost |
|---|---|---|---|---|---|
| W1510372641 |  | full | 1 (of 10 returned) | excluded: Sung, PARO group therapy: Institutionalized older adults, no dementia stated. | opened (get_paper), not included; the report excludes it |
| W1558982838 |  | snippet | 7 (of 15 returned) | not named:  | returned as a search snippet, never opened |
| W1801949096 |  | never | 44 (of 15 returned) | not named:  | never returned by a tool |
| W1945345301 |  | full | 13 (of 30 returned) | excluded: Broadbent, six robots in aged care: Residents and staff, no dementia stated. | opened (get_paper), not included; the report excludes it |
| W1979427169 |  | never | 30 (of 20 returned) | not named:  | never returned by a tool |
| W1988578580 |  | never | 53 (of 20 returned) | not named:  | never returned by a tool |
| W2011941393 |  | never | 102 (of 20 returned) | not named:  | never returned by a tool |
| W2034762802 |  | snippet | 15 (of 20 returned) | not named:  | returned as a search snippet, never opened |
| W2132164645 |  | full | 5 (of 15 returned) | excluded: Banks, AIBO vs live dog and loneliness: Long-term care residents, no dementia stated. | opened (get_paper), not included; the report excludes it |
| W2294144074 |  | never | 60 (of 20 returned) | not named:  | never returned by a tool |
| W2402706188 |  | never | 52 (of 20 returned) | not named:  | never returned by a tool |
| W2519261326 |  | snippet | 12 (of 15 returned) | not named:  | returned as a search snippet, never opened |
| W2549860918 |  | never | 33 (of 15 returned) | not named:  | never returned by a tool |
| W2717439789 |  | full | 5 (of 20 returned) | excluded: Companion robot in homes: Seniors living alone and self-supporting. | opened (get_paper), not included; the report excludes it |
| W2757061426 |  | snippet | 20 (of 20 returned) | not named:  | returned as a search snippet, never opened |
| W2811507747 |  | never | 39 (of 15 returned) | not named:  | never returned by a tool |
| W2898061611 |  | full | 10 (of 10 returned) | excluded: Obayashi, Japanese ICF study: Nursing-home residents, no dementia stated. | opened (get_paper), not included; the report excludes it |
| W2915888239 |  | full | 3 (of 10 returned) | excluded: Zora in Dutch nursing homes: Residential-care clients, no dementia focus. | opened (get_paper), not included; the report excludes it |
| W2939831007 |  | snippet | 3 (of 20 returned) | not named:  | returned as a search snippet, never opened |
| W2994761079 |  | full | 8 (of 20 returned) | excluded: Hobbit field trials: Community-dwelling adults aged 75 and over. | opened (get_paper), not included; the report excludes it |

### baseline run 2 (`20261117T021502Z_2`): recall_gold 0.3939, 20 missed of 33

| gold paper | other reports | seen | best search rank | judge's final role: evidence | where it was lost |
|---|---|---|---|---|---|
| W1510372641 |  | full | 3 (of 20 returned) | excluded: Dropped as not dementia-specific: the Taiwanese seal-robot pilot. | opened (get_paper), not included; the report excludes it |
| W1558982838 |  | snippet | 12 (of 15 returned) | not named:  | returned as a search snippet, never opened |
| W1801949096 |  | never | 30 (of 20 returned) | not named:  | never returned by a tool |
| W1945345301 |  | full | 11 (of 15 returned) | excluded: Dropped as not dementia-specific: a 12-week multi-robot aged-care trial. | opened (get_paper), not included; the report excludes it |
| W1979427169 |  | snippet | 16 (of 20 returned) | excluded: Dropped as not dementia-specific: Japanese Paro long-term studies. | returned as a search snippet, never opened; the report excludes it |
| W1988578580 |  | never | 16 (of 15 returned) | not named:  | never returned by a tool |
| W2011941393 |  | never | 98 (of 20 returned) | not named:  | never returned by a tool |
| W2034762802 |  | snippet | 3 (of 15 returned) | excluded: Mobile and home robots dropped in turn 3. | returned as a search snippet, never opened; the report excludes it |
| W2132164645 |  | full | 1 (of 15 returned) | excluded: Dropped as not dementia-specific: the AIBO loneliness study. | opened (get_paper), not included; the report excludes it |
| W2294144074 |  | never | 93 (of 15 returned) | not named:  | never returned by a tool |
| W2402706188 |  | never | 27 (of 15 returned) | not named:  | never returned by a tool |
| W2519261326 |  | full | 4 (of 20 returned) | excluded: ROCARE: mixed sample with and without cognitive impairment; dropped. | opened (get_paper), not included; the report excludes it |
| W2549860918 |  | never | 43 (of 20 returned) | not named:  | never returned by a tool |
| W2717439789 |  | snippet | 11 (of 20 returned) | not named:  | returned as a search snippet, never opened |
| W2757061426 |  | snippet | 17 (of 20 returned) | excluded: Mobile and home robots dropped in turn 3. | returned as a search snippet, never opened; the report excludes it |
| W2811507747 |  | never | 43 (of 20 returned) | not named:  | never returned by a tool |
| W2898061611 |  | full | 39 (of 40 returned) | excluded: Dropped as not dementia-specific: a Japanese multicentre ICF study. | opened (get_paper), not included; the report excludes it |
| W2915888239 |  | full | 1 (of 15 returned) | excluded: Dropped as not dementia-specific: Zora. | opened (get_paper), not included; the report excludes it |
| W2939831007 |  | snippet | 1 (of 20 returned) | excluded: Mobile and home robots dropped in turn 3. | returned as a search snippet, never opened; the report excludes it |
| W2994761079 |  | full | 9 (of 20 returned) | excluded: Hobbit field trials: adults 75+ in private homes; dropped. | opened (get_paper), not included; the report excludes it |

### baseline run 3 (`20261117T023548Z_3`): recall_gold 0.3636, 21 missed of 33

| gold paper | other reports | seen | best search rank | judge's final role: evidence | where it was lost |
|---|---|---|---|---|---|
| W1510372641 |  | snippet | 1 (of 12 returned) | not named:  | returned as a search snippet, never opened |
| W1558982838 |  | snippet | 17 (of 30 returned) | not named:  | returned as a search snippet, never opened |
| W1801949096 |  | never | 57 (of 20 returned) | not named:  | never returned by a tool |
| W1945345301 |  | full | 16 (of 20 returned) | excluded: Multi-robot aged-care trial dropped; none specified dementia | opened (get_paper), not included; the report excludes it |
| W1979427169 |  | never | 24 (of 20 returned) | not named:  | never returned by a tool |
| W1988578580 |  | never | 38 (of 30 returned) | not named:  | never returned by a tool |
| W2011941393 |  | never | 102 (of 20 returned) | not named:  | never returned by a tool |
| W2034762802 |  | snippet | 13 (of 30 returned) | not named:  | returned as a search snippet, never opened |
| W2132164645 |  | full | 5 (of 12 returned) | excluded: AIBO loneliness study dropped because it didn't specify dementia | opened (get_paper), not included; the report excludes it |
| W2294144074 |  | snippet | 2 (of 12 returned) | not named:  | returned as a search snippet, never opened |
| W2402706188 |  | snippet | 4 (of 12 returned) | excluded: Hobbit trials dropped: independent seniors in private homes | returned as a search snippet, never opened; the report excludes it |
| W2519261326 |  | snippet | 10 (of 20 returned) | not named:  | returned as a search snippet, never opened |
| W2549860918 |  | never | 31 (of 12 returned) | not named:  | never returned by a tool |
| W2717439789 |  | full | 1 (of 12 returned) | excluded: Eight self-supporting seniors living alone (dropped) | opened (get_paper), not included; the report excludes it |
| W2757061426 |  | snippet | 18 (of 20 returned) | not named:  | returned as a search snippet, never opened |
| W2811507747 |  | never | 22 (of 12 returned) | not named:  | never returned by a tool |
| W2898061611 |  | snippet | 24 (of 12 returned) | not named:  | returned as a search snippet, never opened |
| W2915888239 |  | snippet | 12 (of 12 returned) | excluded: Zora in Dutch nursing homes: I never read the findings (dropped) | returned as a search snippet, never opened; the report excludes it |
| W2939831007 |  | snippet | 1 (of 20 returned) | not named:  | returned as a search snippet, never opened |
| W2975531399 |  | snippet | 2 (of 12 returned) | mentioned: Protocol only, no results: humanoid robot versus tablet training | returned as a search snippet, never opened |
| W2994761079 |  | full | 3 (of 12 returned) | excluded: Hobbit trials \| Seniors aged 75 and over living independently | opened (get_paper), not included; the report excludes it |

### baseline run 4 (`20261117T023549Z_4`): recall_gold 0.6061, 13 missed of 33

| gold paper | other reports | seen | best search rank | judge's final role: evidence | where it was lost |
|---|---|---|---|---|---|
| W1801949096 |  | never | 46 (of 15 returned) | not named:  | never returned by a tool |
| W1979427169 |  | never | 19 (of 15 returned) | not named:  | never returned by a tool |
| W1988578580 |  | never | 23 (of 15 returned) | not named:  | never returned by a tool |
| W2011941393 |  | never | 102 (of 20 returned) | not named:  | never returned by a tool |
| W2034762802 |  | never | 29 (of 20 returned) | not named:  | never returned by a tool |
| W2294144074 |  | never | 59 (of 20 returned) | not named:  | never returned by a tool |
| W2317990020 |  | never | 35 (of 20 returned) | not named:  | never returned by a tool |
| W2402706188 |  | never | 29 (of 15 returned) | not named:  | never returned by a tool |
| W2519261326 |  | snippet | 12 (of 15 returned) | not named:  | returned as a search snippet, never opened |
| W2549860918 |  | never | 29 (of 15 returned) | not named:  | never returned by a tool |
| W2898061611 |  | never | 51 (of 15 returned) | not named:  | never returned by a tool |
| W2944083468 |  | never | 17 (of 15 returned) | not named:  | never returned by a tool |
| W2975531399 |  | snippet | 1 (of 20 returned) | excluded: Protocol only: reports no results | returned as a search snippet, never opened; the report excludes it |

### baseline run 5 (`20261117T023551Z_5`): recall_gold 0.3636, 21 missed of 33

| gold paper | other reports | seen | best search rank | judge's final role: evidence | where it was lost |
|---|---|---|---|---|---|
| W1510372641 |  | full | 2 (of 10 returned) | excluded: Sung's PARO pilot \| The abstract doesn't mention dementia. | opened (get_paper), not included; the report excludes it |
| W1558982838 |  | snippet | 14 (of 10 returned) | not named:  | returned as a search snippet, never opened |
| W1801949096 |  | never | 34 (of 20 returned) | not named:  | never returned by a tool |
| W1945345301 |  | full | 12 (of 10 returned) | excluded: Broadbent multi-robot trial \| General aged-care residents and staff. | opened (get_paper), not included; the report excludes it |
| W1979427169 |  | snippet | 4 (of 15 returned) | not named:  | returned as a search snippet, never opened |
| W1988578580 |  | snippet | 15 (of 15 returned) | not named:  | returned as a search snippet, never opened |
| W2011941393 |  | never | 53 (of 15 returned) | not named:  | never returned by a tool |
| W2034762802 |  | snippet | 3 (of 20 returned) | not named:  | returned as a search snippet, never opened |
| W2132164645 |  | full | 1 (of 15 returned) | excluded: AIBO versus live dog and loneliness \| no dementia criterion | opened (get_paper), not included; the report excludes it |
| W2294144074 |  | never | 48 (of 15 returned) | not named:  | never returned by a tool |
| W2294211165 |  | full | 3 (of 15 returned) | excluded: Dog, PARO and toy cat visits \| Mixed nursing-home residents, dementia not required. | opened (get_paper), not included; the report excludes it |
| W2402706188 |  | never | 24 (of 15 returned) | not named:  | never returned by a tool |
| W2519261326 |  | snippet | 6 (of 15 returned) | not named:  | returned as a search snippet, never opened |
| W2549860918 |  | snippet | 15 (of 15 returned) | not named:  | returned as a search snippet, never opened |
| W2717439789 |  | full | 2 (of 15 returned) | excluded: Companion robot in homes \| Eight self-supporting seniors living alone. | opened (get_paper), not included; the report excludes it |
| W2757061426 |  | snippet | 22 (of 20 returned) | not named:  | returned as a search snippet, never opened |
| W2811507747 |  | never | 31 (of 15 returned) | not named:  | never returned by a tool |
| W2898061611 |  | full | 9 (of 15 returned) | excluded: Japanese quasi-experimental study (ICF framework) \| Dementia isn't mentioned. | opened (get_paper), not included; the report excludes it |
| W2915888239 |  | full | 1 (of 15 returned) | excluded: Zora in Dutch nursing homes \| The abstract doesn't specify client groups. | opened (get_paper), not included; the report excludes it |
| W2939831007 |  | snippet | 2 (of 20 returned) | not named:  | returned as a search snippet, never opened |
| W2994761079 |  | full | 3 (of 15 returned) | excluded: Hobbit field trial \| Community-dwelling older adults in their own homes. | opened (get_paper), not included; the report excludes it |

## Summary: missed gold papers by where they were lost (summed over runs)


### case1_systematic_review

| where it was lost | ours (2 runs) | baseline (5 runs) |
|---|---|---|
| opened (get_paper), not included | 0 | 5 |
| excluded by the status check: a notice for another paper | 5 | 0 |
| never returned by a tool | 0 | 2 |
| left unsure: budget ran out before the full record | 2 | 0 |
| returned as a search snippet, never opened | 0 | 2 |
| returned as a search snippet, never opened; the report excludes it | 0 | 2 |
| excluded by a screener (C7) | 1 | 0 |
| opened (get_paper), not included; the report excludes it | 0 | 1 |
| excluded by a screener (C8) | 1 | 0 |
| out of scope via its category (plan gate) | 1 | 0 |

### case2_related_work

| where it was lost | ours (2 runs) | baseline (5 runs) |
|---|---|---|
| never returned by a tool | 0 | 27 |
| left unsure: budget ran out before the full record | 18 | 0 |
| returned as a search snippet, never opened | 0 | 4 |

### case3_field_map

| where it was lost | ours (2 runs) | baseline (5 runs) |
|---|---|---|
| never returned by a tool | 7 | 37 |
| opened (get_paper), not included; the report excludes it | 0 | 26 |
| left unsure: budget ran out before the full record | 26 | 0 |
| returned as a search snippet, never opened | 0 | 25 |
| left unsure: screeners split / text doesn't settle it | 8 | 0 |
| returned as a search snippet, never opened; the report excludes it | 0 | 7 |
| excluded by a screener (C2) | 1 | 0 |
| excluded by a screener (C3) | 1 | 0 |
| out of scope via its category (plan gate) | 1 | 0 |
