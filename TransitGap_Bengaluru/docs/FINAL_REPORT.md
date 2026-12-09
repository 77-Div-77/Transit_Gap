# TransitGap Bengaluru
## GIS-based multimodal accessibility and feeder connectivity prioritization

Punith M Reddy (IMT2024041) · Avi Mathur (BT2024026) · Harsh Kumar (BT2024008) · Divyanshu Ghosh (IMT2024068)

### Abstract

This study estimates access to Namma Metro across the five corporations of Greater Bengaluru. We combine a pedestrian graph, directional BMTC patterns, mapped metro entrances and native WorldPop 2025 counts. Of 6,048,447 measured residents, 50.25% qualify through direct walking or a verified modelled bus–metro connection. The model classifies 17.47% as underserved and 32.27% as unresolved. In Kundalahalli a maximal-covering model selects three sites on a 4.97 km inbound feeder and reaches an additional 2,381 residents, versus 2,045 for a simple heuristic. The mathematical result applies to an explicitly screened route catalogue. Field verification remains pending.

### Background and questions

Local stops provide limited information about a complete journey. Safe crossings, useful travel direction and access to a station entrance can determine whether a transfer works. We ask where people lack qualifying access, which stations have weak structural feeder links, how gaps differ across wards and which feasible set of up to three stops reaches the most additional residents.

### Literature

Kori, Srikanth and Dey (2026) motivate evaluating feeder integration and transfer experience in Bengaluru. We use their problem framing while commuter perceptions remain outside our spatial dataset. Rathod, Joshi and Arkatkar (2025) motivate combining distinct dimensions in a transparent normalized index. Church and ReVelle (1974) provide the maximal covering formulation. We constrain their facility model to candidate sites on a common feasible route and count only incremental access.

### Study area, inputs and preprocessing

The GBA study area covers 369 wards in Central (63), East (50), North (72), South (72) and West (112). The ward geometry comes from the Bengaluru Votes mirror and counts are checked against the Karnataka reservation schedules. The December 2026 model uses pinned unofficial Vonter BMTC and BMRCL GTFS, BMRCL and JICA operational references, and OpenStreetMap streets and gates from a BBBike extract. The population surface is WorldPop India 2025 R2025A v1 constrained 100 m counts.

The source bus layer has 10,171 unique stop IDs. The active-day analysis includes 5,160 stops in the buffered study and transfer search. The browser overlay displays 8,264 local pattern geometries. The 4,617 city-ward route IDs represent distinct boardable service choices, not pattern geometries. The model includes 88 metro stations and four line features.

Geometry and stable keys are checked before building the projected EPSG:32643 database. We normalize stop visits into ordered patterns and split street intersections where topology permits. The pedestrian and driveable graphs follow distinct access and direction rules. The native count raster remains on its original grid. All maps use its ward allocations rather than resampled population counts.

### Walking and integration

The first leg qualifies at 400 m to a bus or 800 m directly to a metro gate. The transfer leg qualifies at 400 m from bus alighting to entrance. Network distances are shortest directed paths with snap connectors. At equal 400 m thresholds, the circular bus analysis covers 82.84% of measured residents and the graph covers 51.51%. A missing route near a potential destination remains unresolved if the graph or gates cannot support a decision.

A bus route witness requires an active directional pattern, a later alighting visit, consistent shape order and a qualifying gate walk. This allows 48.17% of measured residents to reach metro via bus and 7.76% to reach metro directly. Their union is 50.25%, because residents with both options count once. The station screen classifies 11 as weak, 23 on watch, 42 stronger and 12 with insufficient evidence. It uses confirmed stops, distinct patterns by route ID and shortest transfer, with no frequency assumption.

### Index and population

The reference index is A = (W + S + T) / 3. W takes the better normalized walk margin after dividing bus and metro distance by their own thresholds. S counts distinct boardable choices and a direct metro option, divides by five and caps at one. T is one for direct access and otherwise reflects the best confirmed transfer margin. Complete component records alone enter the weighted mean. For cell i and ward j, p_ij = count_i × fraction_ij. The ward index is Σ(p_ij × A_i) / Σp_ij over scored residents. The area fraction approximates uniform within-cell density.

About 3,039,444 residents qualify, 1,056,914 lack qualifying access and 1,952,089 remain unresolved. The score averages 0.541 across 65.37% of measured residents with complete index scores. Sampigehalli has the largest confirmed headcount gap at 23,746. Aruna Asif Ali Ward has the highest confirmed gap share at 83.73%. The priority rankings answer different questions.

### Pilot and feeder optimization

Kundalahalli ranks first after comparing the twenty largest gaps using severity, existing access and plausibility of connecting to roads and metro entrances. Its 23,737 confirmed gap residents form the objective pool. The screen considers eligible road nodes, walking reach, spacing, turn and access tags where available, and approaches to confirmed gates. Of 505 records, 36 qualify for desktop consideration. The reference catalogue contains 555 inbound options with a maximum 7.5 km route length and circuity of 1.8. The catalogue uses a standalone inbound concept because an existing service extension could not be verified.

Let x_j select candidate j, y_i cover underserved cell i and z_r activate inbound path r. Maximize Σ p_i y_i with Σ x_j ≤ B and Σ z_r ≤ 1. Enforce x_j ≤ Σ z_r over routes containing j and y_i ≤ Σ a_ij x_j over reachable sites. All variables are binary and a_ij is the directed pedestrian reach indicator. This gives each cell one objective contribution. HiGHS and exhaustive enumeration agree for budgets zero to three.

### Scenario results

| Scenario | Qualifying share | Additional residents | Remaining underserved | Inbound length |
|---|---:|---:|---:|---:|
| Baseline | 22.69% | 0 | 23,737 | — |
| Heuristic F156 | 27.13% | 2,045 | 21,692 | 4.44 km |
| Optimized F548 | 27.86% | 2,381 | 21,356 | 4.97 km |

Shares use 46,005 measured pilot residents, including 11,831 unresolved. F548 runs through C0448, C0093 and C0114 and ends near SAP Labs, about 260 m by foot from Kundalahalli metro gate B. Its path is 1.395 km longer than the chord. The 5.18 percentage-point increase is 22.82% relative to baseline coverage. The gain exceeds the heuristic by 336 residents. The optimized two-stop alternative reaches 2,045, or 85.9% of the three-stop gain.

### Accuracy and sensitivity

Ten independently computed paths on the same OSM graph agreed with stored threshold decisions. Twelve existing bus patterns passed directed continuity checks. Checks also verified 555 feeder paths and 323 coverage links. These tests cover internal consistency. All 14 field sample locations are unvisited and no independent positional or walking errors are available.

Across 12 threshold pairs, a bus reach limit of 300, 400, 500 or 800 m with metro fixed at 800 m gives city coverage of 36.75%, 50.25%, 61.04% and 79.02%, respectively. Optimal stop IDs can change. Alternative index weights yield Spearman correlations of 0.9864–0.9921 against equal weights and retain Kundalahalli. F548 survives a 5 km cap and 1.4 circuity. The 24 route tests use the same precomputed alternatives.

### Discussion and conclusion

The two- and three-stop proposals both warrant an on-site check. The third stop adds 336 potential beneficiaries at roughly 535 m of extra inbound travel. Inspect access at C0448, legal turning movements, gate B conditions, layover space and a workable return run. Unofficial feeds, different reference years, estimated population, missing gates, incomplete street tags and limited validation make service readiness uncertain. The reported population gains describe potential access. Observed travel, operating costs and ridership would require separate evidence.

### References and sources

Kori, V., Srikanth, S., & Dey, S. (2026). Evaluating multimodal integration of metro and feeder bus services in Bengaluru using integrated analytical and perception based methods. Multimodal Transportation, 5(2), 100287. https://doi.org/10.1016/j.multra.2025.100287

Rathod, R., Joshi, G., & Arkatkar, S. (2025). Composite Accessibility Index: A Novel and Holistic Measure for Evaluating Transit Accessibility. Transportation Research Record. https://doi.org/10.1177/03611981241270156

Church, R., & ReVelle, C. (1974). The maximal covering location problem. Papers in Regional Science, 32, 101–118. https://doi.org/10.1111/j.1435-5597.1974.tb00902.x

Greater Bengaluru ward data. Bengaluru Votes mirror and Karnataka final ward reservation schedules. https://github.com/snarayanank2/bengaluru-votes

Vonter. BMTC and BMRCL GTFS datasets. https://github.com/Vonter/bmtc-gtfs and https://github.com/Vonter/bmrcl-gtfs. BMRCL service references at https://www.bmrc.co.in/metro-timings/

OpenStreetMap contributors. Pedestrian and road data distributed via BBBike. https://www.openstreetmap.org/copyright

WorldPop, University of Southampton. India population counts, 2025 constrained R2025A v1. https://hub.worldpop.org/geodata/summary?id=73807

Pinned commits, dates and licence notes appear in data/metadata/source_manifest.csv and docs/DATA_SOURCES.md. See docs/FINAL_TRACEABILITY.md for validation coverage and results/final_results.json for exact presentation values.
