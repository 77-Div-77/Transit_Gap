# Stage 6 | Is the Kundalahalli feeder worth investigating?

**Take the two-stop and three-stop alternatives to field review.** The third site adds 336 potential beneficiaries for 535 m more inbound travel. Two stops already capture 85.9% of the three-stop gain. Cost, safe boarding and return operations remain unknown, so these results support a shortlist rather than a deployment decision.

## Comparable scenarios

All cases use the same 46,004.74 estimated residents in East ward 37. WorldPop 2025 counts are allocated by the fraction of each native pixel inside the ward. Existing access means an 800 m walk to metro or a 400 m walk to a qualifying bus with an onward transfer of at most 400 m. Both interventions permit up to three boarding sites on one inbound path from the same 36 sites and 555 alternatives. The limits are 7.5 km and 1.8 times endpoint separation.

| Scenario | Qualifying residents | Gain | Confirmed gap | Coverage | Change in points | Gap reduction |
|---|---:|---:|---:|---:|---:|---:|
| Existing | 10,437 | 0 | 23,737 | 22.69% | 0 | 0 |
| Heuristic F156 | 12,481 | 2,045 | 21,692 | 27.13% | +4.44 | 8.61% |
| Optimized F548 | 12,818 | 2,381 | 21,356 | 27.86% | +5.18 | 10.03% |

About 11,831 residents (25.72%) remain unresolved in all three cases. They stay in the denominator and never count as gains. Figures are rounded separately. The optimized change of 5.18 percentage points equals a 22.82% increase relative to baseline coverage. Its incremental gain exceeds the heuristic by 336 residents (16.45%). These estimates describe potential access, not predicted trips.

F156 is 4.437 km with 1.124 km excess over the straight chord. F548 is 4.972 km with 1.395 km excess. These are new inbound services, so no existing route detour can be inferred. Both require operational review. Per-run enumeration and heuristic times, plus original MILP times, are in the budget CSV. Timings exclude network preparation.

## Budget choice

| Stop limit | Optimized gain | Marginal gain | Heuristic gain | Heuristic marginal |
|---|---:|---:|---:|---:|
| 0 | 0 | 0 | 0 | 0 |
| 1 | 1,377 | 1,377 | 1,377 | 1,377 |
| 2 | 2,045 | 668 | 1,695 | 318 |
| 3 | 2,381 | 336 | 2,045 | 350 |

The methods agree at zero and one. With two stops the optimizer picks C0093 and C0114. With three it adds C0448. The heuristic adds C0104 instead, duplicating more catchment population. Each gain uses the union of cell IDs. Stage 6 reproduced all eight Stage 5 selections and objectives by enumeration and ranked selection. Enumeration maximizes population then prefers fewer stops, shorter routes and lexical IDs. Optimality is confined to the catalogue.

## What changes the conclusion?

**Walking limits matter most for location choice.** Twelve combinations use cached directed walking distances, with unmatched and uncertain destinations reclassified under each limit. The transfer limit stays at 400 m. With metro fixed at 800 m, city coverage rises from 36.75% to 50.25%, 61.04% and 79.02% as the bus limit increases from 300 to 400, 500 and 800 m. The corresponding pilot baseline shares are 17.35%, 22.69%, 30.40% and 52.72%. City and pilot confirmed coverage never fall as either limit increases.

The optimization recomputes eligible gap demand and feeder walks for each pair. At 300 m bus access the choice becomes C0081, C0132 and C0293. At 500 m it becomes C0293, C0345 and C0410. At 800 m only C0014 and C0114 are needed for the best gain of 1,481 residents. More permissive walking can shrink the incremental benefit because existing service already reaches more people. Changing only metro distance preserves the reference sites. These comparisons hold the original site and path catalogue fixed. New sites excluded by Stage 5 screening cannot enter the sensitivity runs.

**The pilot is stable under the tested index weights.** Reweight W, S and T equally or assign 0.60 to one and 0.20 to each other. Recompute weighted means over scored population only. Spearman correlations with equal weights are 0.9921 for walking, 0.9864 for service and 0.9871 for transfers. Thirty-four wards remain among the lowest 37, including Kundalahalli, Bharathi Nagar and Kaggadasapura. Replacing the index term in the Stage 5 shortlist keeps Kundalahalli first in all four runs. Its accessibility rank is 13th or 14th from the bottom. Weights do not redefine threshold eligibility.

**Route feasibility has a clear breakpoint in the tested grid.** Across 24 combinations, 5 km and a ratio of 1.4 retain F548. At 4.5 km and 1.8, F156 reaches 2,045 with two stops. At 4 km and 1.8, F302 reaches 1,927. A strict 1.2 ratio at 5 km leaves only six eligible sites and a gain of 894. At 7.5 km and 1.2 the original stops return on the longer F551. The tested upper limits equal the Stage 5 catalogue bounds.

## Reliability

The graph checks support numerical reproducibility. Unofficial GTFS can omit routes or service changes. Its December 2026 snapshot and 2025 population surface differ in time. Modelled pixel counts and uniform fractional allocation can misplace residents near ward edges. OSM omissions, gate availability, snapped connectors, crossings and the assumed distance limits can change the result. Structural service does not measure frequency or waiting. Road tags do not establish physical boarding safety, permissions or turnaround space.

**Field verification remains incomplete.** All 14 records are unvisited. See the [validation and field plan](validation_summary.md), [nine-page atlas](../maps/stage6/Stage6_Atlas.pdf) and [calculation tables](../results/stage6). The next decision depends on surveying C0448 and the gate B crossing as well as checking the two-stop option.
