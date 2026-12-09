# TransitGap Bengaluru · 15-slide script

Slide time 16:30. Add a 2:00 demo after slide 12 and 0:30 for handoffs. Total 19:00.

## 01 · TransitGap Bengaluru (35 seconds)

**Main point** — GIS-based multimodal accessibility and feeder connectivity

- Punith M Reddy · IMT2024041
- Avi Mathur · BT2024026
- Harsh Kumar · BT2024008
- Divyanshu Ghosh · IMT2024068
- Group number · confirm before presenting

**Say** — Our GIS study measures how residents can walk to and connect with Namma Metro. We use citywide evidence to choose a pilot and evaluate a feeder under explicit constraints.

**Technical explanation** — This is a model of access for the 9 December 2026 service snapshot with WorldPop 2025 counts.

**Transition** — Why proximity alone falls short.

**Asset** — maps/final/01_Greater_Bengaluru_and_its_five_corporations.png

## 02 · A stop nearby is only part of the trip (55 seconds)

**Main point** — Background and literature

- Kori et al. (2026) · Bengaluru transfers
- Rathod et al. (2025) · composite index
- Church & ReVelle (1974) · maximal coverage

**Say** — Kori and colleagues motivate checking transfers and traveller experience. Rathod and colleagues motivate a transparent composite index. Church and ReVelle provide the basis for maximizing covered demand under a facility budget.

**Technical explanation** — We bring these ideas together with directed paths and an explicit statement of what the model cannot observe, including reliability.

**Transition** — Our questions and model boundary.

**Asset** — maps/final/02_Bus_and_metro_networks.png

## 03 · Where would a feeder help most? (55 seconds)

**Main point** — Problem and five objectives

- Map BMTC and metro networks
- Measure walking access
- Score bus–metro integration
- Locate population-weighted gaps
- Design a feeder with up to three stops

**Say** — We ask where underserved residents are located and how a feeder can improve access without counting a resident twice.

**Technical explanation** — The budget limits selected stops. One prevalidated inbound path links them to metro.

**Transition** — How raw data become a scenario.

**Asset** — Editable slide text and figures

## 04 · From spatial layers to feeder scenarios (65 seconds)

**Main point** — End-to-end methodology

- Clean → project → build networks
- Measure walks → verify route order
- Allocate residents → rank wards
- Screen roads → optimize → compare

**Say** — We harmonized geometry, built directed graphs, scored access and intersected population cells with ward boundaries. We then screened a pilot and compared scenarios.

**Technical explanation** — Each output is keyed by the corresponding cell, ward, route or candidate ID so the result can be audited.

**Transition** — Where the analysis applies.

**Asset** — Editable slide text and figures

## 05 · Five corporations and 369 wards (60 seconds)

**Main point** — Study area and inputs

- 10,171 BMTC stops · 5,160 analysed
- 5,005 route IDs · 8,657 patterns
- 4,617 boardable IDs in city wards
- 88 metro stations · 9 Dec 2026
- WorldPop 2025 population counts

**Say** — We mapped 369 wards across five corporations. One route ID can include several directional stop sequences. The web map shows 8,264 local pattern geometries. We use unofficial service feeds and 2025 population estimates.

**Technical explanation** — UTM 43N, EPSG:32643, measures local distances in metres. The native count raster is not resampled for the population overlay.

**Transition** — The dataset as implemented in QGIS.

**Asset** — maps/final/01_Greater_Bengaluru_and_its_five_corporations.png

## 06 · How QGIS integrates the data (60 seconds)

**Main point** — Data integration and preprocessing

- EPSG:32643 for vector analysis
- Stable IDs and geometry checks
- Directed pedestrian and road graphs
- QGIS layout export shown

**Say** — The layout shows ward boundaries, stops, routes and metro lines in the actual QGIS project. The metre-based coordinate system lets us compare walking and road distances.

**Technical explanation** — We retain source geometry and apply edits or visualization styles to derived data. Use the layer tree to locate the cleaned sources and results.

**Transition** — Compare circles with actual network paths.

**Asset** — maps/final/02_Bus_and_metro_networks.png

## 07 · Walking limits change who qualifies (70 seconds)

**Main point** — Walking accessibility

- 400 m bus walk · 800 m metro walk
- 400 m transfer to a mapped gate
- 82.84% within a circular bus buffer
- 51.51% within a network walk
- QGIS layout export

**Say** — The straight line is a lower bound. The pedestrian graph includes connectors from snapped origins and destinations. Crossings and disconnected links can increase the distance or leave it unresolved.

**Technical explanation** — A qualifying assisted trip requires a boardable pattern with later alighting and a walk to the gate. The two bus percentages use the same population denominator.

**Transition** — Combine initial walking, choice and interchange.

**Asset** — maps/final/04_How_far_is_a_bus_stop_on_foot.png

## 08 · Three components measure access (75 seconds)

**Main point** — Multimodal accessibility index

- A = (W + S + T) / 3
- W · first-walk distance margin
- S · reachable choices, capped at five
- T · transfer margin or direct access

**Say** — Each component runs from zero to one. W takes the better normalized walk, S counts distinct accessible route options and T rewards a short confirmed transfer or direct metro access.

**Technical explanation** — Equal weights are a reference, while the weighted sum is only evaluated for complete component records. The binary coverage test is separate from the index.

**Transition** — Give each resident their share in ward findings.

**Asset** — Editable slide text and figures

## 09 · Population weights reveal ward differences (70 seconds)

**Main point** — Population-weighted accessibility

- 50.25% qualify for metro access
- 17.47% confirmed underserved
- 32.27% unresolved · kept separate
- Weighted mean 0.541 across 65.37% with complete scores

**Say** — We assign a cell share to each ward by intersection area. The city index is the sum of score times population over the population with a complete score.

**Technical explanation** — A cell with zero measured population contributes no weight. Splitting one boundary cell across wards preserves the count. Uncertain transfers could change classification. The logical coverage range is 50.25 to 82.53 percent. Of classified residents, 74.20 percent qualify.

**Transition** — Locate the confirmed gap.

**Asset** — maps/final/06_Population-weighted_ward_accessibility.png

## 10 · Kundalahalli ranked first for the pilot (75 seconds)

**Main point** — Underserved areas and pilot choice

- 23,737 confirmed gap residents
- Seven nearby anchor stations
- 21 eligible road junctions
- Citywide · 11 weak, 23 watch
- 42 stronger, 12 insufficient evidence

**Say** — The pilot is East ward 37. From the twenty largest gaps, selection also considered weak access, nearby gate anchors and plausible road connections.

**Technical explanation** — Unresolved access stays separate. The confirmed ward gap is the pool for the incremental objective. Sampigehalli and Yamalur had no qualifying anchor within five kilometres of their centroids.

**Transition** — Turn possible sites into valid inbound options.

**Asset** — maps/final/07_Where_residents_lack_qualifying_metro_access.png

## 11 · One route can serve up to three sites (95 seconds)

**Main point** — Feasibility and optimization

- Maximize unique residents reached
- Binary x stops ≤ 3 · z routes ≤ 1
- Count y once per reachable cell
- 36 sites on 555 screened paths
- 7.5 km · 1.8× · approval pending

**Say** — Candidate stops lie on eligible roads and require an evidenced pedestrian link. Each selected site must sit on the same activated inbound path.

**Technical explanation** — Binary x selects stops, y indicates cell coverage and z activates a route. Sum x is at most three. y is capped by the reachable selected stops and counts each cell once. HiGHS matched enumeration. The optimum applies only to this catalogue. The heuristic ranks sites by standalone reach and checks compatibility.

**Transition** — Compare the actual competing scenarios.

**Asset** — maps/final/09_Kundalahalli_feeder_candidates.png

## 12 · Three stops add access for 2,381 residents (85 seconds)

**Main point** — Comparable pilot scenarios

- Baseline · 22.69%
- Heuristic · 27.13% · +2,045 · 4.44 km
- Optimized · 27.86% · +2,381 · 4.97 km
- Gain over baseline · 5.18 points
- Two stops also reach +2,045

**Say** — F548 is a 4.97 km inbound route ending near the SAP Labs transfer. The three selected stops are C0448, C0093 and C0114.

**Technical explanation** — The difference over heuristic is about 336 residents. Two optimized stops deliver 85.9% of the three-stop gain. All shares use the same 46,005 measured residents.

**Transition** — Run the two-minute offline demo before slide 13.

**Asset** — maps/final/11_How_the_feeder_changes_metro_access.png

## 13 · Ranking is stable across weight choices (75 seconds)

**Main point** — Accuracy and sensitivity

- 10 walks rechecked on the same graph
- 0 of 14 visits complete
- Ward rank correlation ≥ 0.986
- 300 / 400 / 500 m give different sites

**Say** — The same-network checks agreed in ten sampled walks. They compare implementations and do not provide independent field accuracy.

**Technical explanation** — Weights preserved the pilot. Different walking thresholds can change selected stops. A 5 km cap and 1.4 circuity still admit F548. Rebuilding candidates gave 38, 36 and 34 sites, matching fixed-catalogue gains of 2,354, 2,381 and 2,336 people.

**Transition** — Describe what must be checked physically.

**Asset** — Editable slide text and figures

## 14 · What needs verification on the ground? (65 seconds)

**Main point** — Discussion and future work

- Unofficial GTFS · seven missing gate sets
- Walking limits affect site choice
- F548 round trip · 11.39 km modelled
- Verify reversal and curb access
- Check gate B and seek approval

**Say** — F548 has a directed road path back, but the bus would have to reverse direction at C0448. F156 faces the same issue at C0093. Even our MF-4A loop needs a reversal. We recommend checking these sites before choosing a service.

**Technical explanation** — Population is modelled. GTFS is unofficial and structural choices replace unverified frequency. No independent walking error can be estimated yet.

**Transition** — Close on the main contribution and files.

**Asset** — maps/final/12_Kundalahalli_field_verification_plan.png

## 15 · Two options for field review (50 seconds)

**Main point** — Conclusion and deliverables

- Two stops · 2,045 potential beneficiaries
- Three stops · 2,381 potential beneficiaries
- Editable QGIS, offline demo and reproducible results

**Say** — The two-stop option gets most of the measured model benefit. The third adds 336 potential beneficiaries for about 535 metres of inbound travel.

**Technical explanation** — Both options depend on safe boarding, turn constraints and real service. The atlas, field checklist and code support review.

**Transition** — End and invite questions.

**Asset** — maps/final/10_Three_proposed_stops_to_Kundalahalli_Metro.png
