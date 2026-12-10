# Kundalahalli feeder study | Stage 5

**Recommendation for field review** — examine a single inbound feeder from southern Kundalahalli to the SAP Labs stop area. The model places three new boarding sites on a 4.972 km road path. From its terminal node, the pedestrian network gives a 260 m walk to Kundalahalli Metro gate B. The service could give **2,381 additional residents** qualifying access, or 10.03% of the confirmed ward gap.

## Why this pilot

The 20 wards with the largest underserved populations were screened for a nearby metro connection, active bus presence and plausible road junctions. Kundalahalli in East ranked first at 83.35 points. Its gap of 23,737 residents (51.60%) exceeds Whitefield’s 21,036 (50.80%). Whitefield scored 78.72 and Agaram 71.74. Sampigehalli and Yamalur have large gaps but no eligible transfer anchor within the initial 5 km centroid screen. This screen can miss opportunities near ward edges.

Kundalahalli has a population-weighted score of 0.232, ten active stops and 21 qualifying junctions. Seven stations passed initial screening and six appeared in the final paths. The pilot contains 446 demand cells with positive underserved ward shares. About 3,288 residents lack accepted pedestrian snaps. They remain in the gap. Another 11,831 residents have unresolved baseline access and receive no credit in the model.

## Intervention budgets

| Limit | Boarding sites | Path | Inbound km | Unique gain | Heuristic gain | Remaining gap |
|---:|---|---|---:|---:|---:|---:|
| 0 | None | Baseline | 0 | 0 | 0 | 23,737 |
| 1 | C0114 | F183 | 3.986 | 1,377 | 1,377 | 22,360 |
| 2 | C0093, C0114 | F156 | 4.437 | 2,045 | 1,695 | 21,692 |
| 3 | C0448, C0093, C0114 | F548 | 4.972 | 2,381 | 2,045 | 21,356 |

The third stop adds 336 residents and 535 m compared with the two-stop optimum. The three-stop heuristic prioritizes individually busy sites whose catchments overlap heavily. Its duplicated weight is 1,507 residents versus 425 for the optimum. The optimized result reaches 336 more residents at the same stop budget. No cost or ridership benefit is inferred.

## Proposed stops in travel order

| Site | Latitude, longitude | Standalone reach | Lost if removed | Mean walk | Maximum walk |
|---|---|---:|---:|---:|---:|
| C0448 | 12.945907, 77.720055 | 482 | 336 | 215 m | 398 m |
| C0093 | 12.948036, 77.718071 | 947 | 523 | 187 m | 390 m |
| C0114 | 12.951879, 77.717482 | 1,377 | 1,097 | 233 m | 388 m |

All three are new tertiary-road sites in Kundalahalli. Mean walks are population weighted. Lost coverage removes one site while holding the others fixed. Shared residents explain why these contributions do not sum to the union. F548 reaches 37 cells and ends 16.65 m from the mapped SAP Labs stop. The route is 1.395 km longer than its endpoint chord. There is no existing route modification or incremental operating-distance estimate.

## Evidence and limitations

Of 505 candidate records, 345 failed spacing, 62 lacked nearby demand, 53 lacked confirmed walk access, eight failed the road path limits and one exceeded the stop offset. The 36 retained sites produced 555 paths. HiGHS reported optimal status and zero gap for all budgets. Exhaustive enumeration agreed across 1,210 feasible sets including the empty set at budget three. These results apply to the generated inbound alternatives only.

The model uses the 9 December 2026 structural service snapshot. Observed trips, capacity, waiting time, fleet cost and service permissions remain unknown. Inspect curb space, road width, safe crossings, turning restrictions, terminal arrangements and the return route before recommending operations. Stage 6 should vary spacing, the 5 km search, route length, circuity and walking limits and compare stability.

See [methodology](STAGE5_METHODOLOGY.md), [maps](../maps/stage5/Stage5_Atlas.pdf), [solutions](../results/stage5/solutions.csv) and [validation](../results/stage5/validation.json).
