# TransitGap Bengaluru · 15-slide script

Slide time 17:10. Add a 2:00 demo after slide 12 and 0:30 for handoffs. Total 19:40.

## 01 · TransitGap Bengaluru (45 seconds)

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

## 02 · A stop nearby is only part of the trip (65 seconds)

**Main point** — Background and literature

- Kori et al. · Bengaluru transfers
- Rathod et al. · composite index
- Church and ReVelle · maximal coverage

**Say** — Kori and colleagues motivate checking transfers and traveller experience. Rathod and colleagues motivate a transparent composite index. Church and ReVelle provide the basis for maximizing covered demand under a facility budget.

**Technical explanation** — We bring these ideas together with directed paths and an explicit statement of what the model cannot observe, including reliability.

**Transition** — Our questions and model boundary.

**Asset** — maps/final/02_Bus_and_metro_networks.png

## 03 · Where would a feeder help most? (60 seconds)

**Main point** — Problem and research questions

- Which wards have confirmed gaps?
- Which stations lack strong bus connections?
- Which feasible set of up to three stops reaches the most people?

**Say** — We ask where underserved residents are located and how a feeder can improve access without counting a resident twice.

**Technical explanation** — The budget limits selected stops. One prevalidated inbound path links them to metro.

**Transition** — How raw data become a scenario.

**Asset** — Editable slide text and figures

## 04 · From spatial layers to feeder scenarios (70 seconds)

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

- GBA boundaries and notifications
- BMTC and BMRCL dated GTFS
- OSM streets and station entrances
- WorldPop 2025 population counts

**Say** — The GBA counters add to 369 wards. Transport comes from pinned unofficial feeds with published metro evidence. WorldPop represents 2025 and the model uses a December 2026 service snapshot.

**Technical explanation** — UTM 43N, EPSG:32643, measures local distances in metres. The native count raster is not resampled for the population overlay.

**Transition** — The dataset as implemented in QGIS.

**Asset** — maps/final/01_Greater_Bengaluru_and_its_five_corporations.png

## 06 · How QGIS integrates the data (65 seconds)

**Main point** — Data integration and preprocessing

- EPSG:32643 for vector analysis
- Stable IDs and geometry checks
- Directed pedestrian and road graphs
- QGIS layout export shown

**Say** — The editable project contains transport, ward, network and population views in one coordinate system. The displayed image is an actual QGIS layout export. Replace it with the local desktop screenshot if captured.

**Technical explanation** — We retain source geometry and apply edits or visualization styles to derived data. Use the layer tree to locate the cleaned sources and results.

**Transition** — Compare circles with actual network paths.

**Asset** — maps/final/02_Bus_and_metro_networks.png

## 07 · Walking limits change who qualifies (75 seconds)

**Main point** — Walking accessibility

- 400 m to bus · 800 m to metro
- 400 m transfer to a mapped gate
- Bus access · 82.84% straight line
- Bus access · 51.51% network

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

- 6,048,447 measured residents
- 65.37% have a complete index
- 0.541 weighted mean on complete cases

**Say** — We assign a cell share to each ward by intersection area. The city index is the sum of score times population over the population with a complete score.

**Technical explanation** — A cell with zero measured population contributes no weight. Splitting one boundary cell across wards preserves the count.

**Transition** — Locate the confirmed gap.

**Asset** — maps/final/06_Population-weighted_ward_accessibility.png

## 10 · Kundalahalli ranked first for the pilot (75 seconds)

**Main point** — Underserved areas and pilot choice

- 1.06 million in the confirmed city gap
- Kundalahalli gap · 23,737 residents
- 51.60% of measured ward residents

**Say** — The pilot is East ward 37. From the twenty largest gaps, selection also considered weak access, nearby gate anchors and plausible road connections.

**Technical explanation** — Unresolved access stays separate. The confirmed ward gap is the pool for the incremental objective.

**Transition** — Turn possible sites into valid inbound options.

**Asset** — maps/final/07_Where_residents_lack_qualifying_metro_access.png

## 11 · One route can serve up to three sites (90 seconds)

**Main point** — Feasibility and optimization

- 505 screened → 36 retained
- 555 directed inbound alternatives
- Maximize Σ population × covered cell
- 7.5 km and 1.8 circuity limits

**Say** — Candidate stops lie on eligible roads and require an evidenced pedestrian link. Each selected site must sit on the same activated inbound path.

**Technical explanation** — Binary x selects stops, y indicates cell coverage and z activates a route. Sum x is at most three. y is capped by the reachable selected stops and counts each cell once. HiGHS matched enumeration.

**Transition** — Compare the actual competing scenarios.

**Asset** — maps/final/09_Kundalahalli_feeder_candidates.png

## 12 · Three stops add access for 2,381 residents (90 seconds)

**Main point** — Comparable pilot scenarios

- Existing · 22.69%
- Heuristic · 27.13% · +2,045
- Optimized · 27.86% · +2,381
- Gain over baseline · 5.18 points

**Say** — F548 is a 4.97 km inbound route ending near the SAP Labs transfer. The three selected stops are C0448, C0093 and C0114.

**Technical explanation** — The difference over heuristic is about 336 residents. Two optimized stops deliver 85.9% of the three-stop gain. All shares use the same 46,005 measured residents.

**Transition** — Run the two-minute offline demo before slide 13.

**Asset** — maps/final/11_How_the_feeder_changes_metro_access.png

## 13 · Ranking is stable across weight choices (75 seconds)

**Main point** — Accuracy and sensitivity

- 12 walking threshold combinations
- Four weighting schemes · ρ ≥ 0.986
- 24 route constraint scenarios
- 10 network rechecks · 0 field visits

**Say** — The same-network checks agreed in ten sampled walks. They compare implementations and do not provide independent field accuracy.

**Technical explanation** — Weights preserved the pilot. Different walking thresholds can change selected stops. A 5 km cap and 1.4 circuity still admit F548.

**Transition** — Describe what must be checked physically.

**Asset** — Editable slide text and figures

## 14 · What needs verification on the ground? (65 seconds)

**Main point** — Discussion and future work

- Visit 14 planned locations
- Check curb, crossing and gate access
- Verify turning and return route
- Obtain service approval

**Say** — The feeder is a standalone inbound concept. We need observations from residential paths, boarding sites, transfer walks and the station gate.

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
