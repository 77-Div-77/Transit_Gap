# TransitGap Bengaluru | Stage 4 findings

**9 December 2026 · 369 wards · five corporations · WorldPop 2025**

Of an estimated 6,048,447 residents with measurable population, **3,039,444 have a qualifying route to metro**. Another **1,056,914 fall outside both qualifying options**. For **1,952,089** the evidence is inconclusive. The confirmed gap is a conservative planning pool. The unresolved share makes it unsafe to interpret the complement of coverage as unmet demand.

| Access measure | Estimated residents | Share |
|---|---:|---:|
| Any active bus stop | 3,115,807 | 51.51% |
| Walk directly to metro | 469,599 | 7.76% |
| Bus with a qualifying onward transfer | 2,913,287 | 48.17% |
| Either metro option | 3,039,444 | 50.25% |
| Confirmed gap | 1,056,914 | 17.47% |
| Unresolved metro access | 1,952,089 | 32.27% |

The two metro options overlap for 343,441 residents. The union counts each cell once. Counts and percentages are rounded independently. The denominator is the in-boundary portion of the supplied raster, not a census estimate. The 2,562 NoData cells have no measurable population.

## How access varies

| Corporation | Metro access | Confirmed gap | Unresolved | Gap residents | Weighted A |
|---|---:|---:|---:|---:|---:|
| West | 62.35% | 9.18% | 28.47% | 137,080 | 0.657 |
| Central | 57.87% | 12.26% | 29.87% | 89,724 | 0.624 |
| South | 52.66% | 13.25% | 34.09% | 173,978 | 0.562 |
| North | 45.71% | 19.67% | 34.62% | 255,962 | 0.503 |
| East | 32.97% | 33.10% | 33.93% | 400,170 | 0.359 |

The equal-weight city index is **0.541** across 3,953,671 residents (65.37%). A further 2,094,776 lack complete component evidence. Confirming one metro option can resolve coverage while other score inputs remain unknown. Among scored residents, 1,121,130 (28.36%) have A below 0.40. This is a separate diagnostic.

## Priorities and visual checks

The eastern concentration on maps 4 and 5 agrees with the ward results. Yamalur ranks third by headcount (23,338) and second by share (80.13%). The largest contiguous group spans 17 wards and 3,906 cells with 159,423 residents. Yamalur contributes the largest share of that group. The next group, led by Mahadevapura, has 71,949 residents. Adjacency does not establish that a single feeder can serve the whole group.

Sampigehalli leads by count (23,746), narrowly ahead of Kundalahalli (23,737). Sampigehalli ranks 17th by share (43.04%). Aruna Asif Ali Ward ranks first by share (83.73%) but 101st by count (3,247). A smaller ward can have severe local exclusion yet contribute fewer residents to the city gap. Use both rankings and inspect unknown shares before choosing sites.

Map 6 distinguishes 11 weak stations, 23 on watch, 42 with stronger evidence and 12 with insufficient data. Hopefarm Channasandra has one qualifying stop, 77 route IDs and a 367 m minimum transfer. Chickpete has two, 65 and 264 m respectively. Both trigger all three flags. Peenya has six unresolved nearby stops and no confirmed transfer, so it stays outside the weak ranking. These are map and data checks only. Field conditions, frequency and reliability have not been verified.

## Stage 5 handover

Use the 21,789 points in underserved_demand, grouped into 430 descriptive clusters. Approximately 125,015 residents have no accepted network snap. Require a verifiable path before crediting those residents. The remaining 931,900 are a starting pool for network testing, with no guarantee of feasible service. Resolve uncertain walks and routes separately.

The validation script checked 86,978 cell IDs against Stage 3, native pixel counts, 16,694 split cells, score bounds, coverage overlap, ranks and population accounting. The native clipped sum matched the reported city total within 0.001 resident. QGIS reopened 44 valid layers and 17 layouts. See [methods](STAGE4_METHODOLOGY.md), [validation](../results/validation/stage4_checks.json) and [tables](../results/tables).
