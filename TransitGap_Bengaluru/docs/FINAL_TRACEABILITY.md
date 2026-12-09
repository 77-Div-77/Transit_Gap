# Proposal traceability

Based on the submitted TransitGap GIS proposal. “Verified” refers to model outputs and reproducibility checks. “Partial” and “Pending” have the consequences stated below. Layer names are GeoPackage identifiers. File paths are relative to the project.

| ID | Proposed requirement | Implementation | Scripts | Data layers | Results | Evidence | Status | Limitation |
|---|---|---|---|---|---|---|---|---|
| R01 | Map BMTC stops | Pinned GTFS and active-day subset | stage2, stage3 | bmtc_stops, stage3_stop_connectivity | map 02 | Referential and geometry checks | Verified | Unofficial dated feed |
| R02 | Map BMTC routes | GTFS shapes and ordered stop patterns | stage2 | bmtc_routes, bmtc_route_stop | map 02 | Stage 2 integrity and missing-shape accounting | Verified | Missing shapes remain flagged |
| R03 | Map operational metro | Dated service set and mapped lines | spatial, stage2, stage3 | metro_stations, metro_lines | map 02 | 88 unique stations and four lines | Verified | Snapshot and station aliases |
| R04 | Assess walkability | Routeable infrastructure and threshold distances | stage2, stage3 | pedestrian_edges, network_controls | stage3_coverage.csv | Stage 6 sampled walks | Partial | No observed comfort, lighting or pavement quality |
| R05 | Straight-line accessibility | Dissolve buffers and compare population at inclusive limits | stage3 | stage3_buffer_bus, stage3_buffer_metro | map 04 | Stage 3 distance lower-bound check | Verified | Does not capture barriers |
| R06 | Network accessibility | Directed weighted graph and connector distances | stage3, src/network.py | stage3_demand_access | map 04 | Monotonic sensitivity and path audit | Verified | Unmapped links and snaps |
| R07 | Entrance transfers | Entrance candidates and walk up to 400 m | stage3 | stage3_transfers, metro_entrances | station CSV | Checked gate and path references | Verified | Seven stations lack mapped entrances |
| R08 | Route continuity | Boarding before alighting on the same directed pattern | stage3 | stage3_route_witnesses | pattern_checks.csv | 12 audited patterns | Verified | No guaranteed timetable connection |
| R09 | Normalized composite | Equal-weight walking, structural choice and transfer scores | stage4, stage4_routes | demand_accessibility_index | map 05 | Unit interval, complete records and normalized weights | Verified | Frequency unavailable |
| R10 | Population weighting | Native pixel counts apportioned by area | stage2, stage4 | population_ward_allocation | city_statistics.csv | Population conservation | Verified | Uniform within a pixel |
| R11 | Ward disparities | Population-weighted score and two gap rankings | stage4 | ward_accessibility_statistics | ward_statistics.csv | SQL-to-CSV reconciliation | Verified | Variable unresolved shares |
| R12 | Identify underserved | Baseline gap distinct from unresolved access | stage4 | underserved_demand | map 07 | Served/gap/unresolved partition | Verified | Dependence on thresholds |
| R13 | Weak feeder integration | Stops, route choices and walking transfer screen | stage4 | weak_metro_connectivity | metro_station_statistics.csv | Station row reconciliation | Verified | Desktop indicators |
| R14 | Pilot site selection | Rank large gaps and screen plausible metro anchors and roads | stage5 | ranked_wards, pilot_area | pilot_ranking.csv | Index-weight reranking | Verified | One pilot |
| R15 | Generate feasible candidates | Screen road nodes and pedestrian demand | stage5 | feeder_candidate_stops, rejected_candidates | candidate_audit.csv | 505 records, 36 retained | Partial | Curb safety unverified |
| R16 | Road limits and route context | One directed inbound feeder from a precomputed catalogue | stage5 | feeder_route_alternatives | alternatives.csv | 555 paths and length/circuity checks | Partial | Standalone service replaces existing-route extension, return run unverified |
| R17 | Maximal-covering model | Binary stop, route and coverage variables | stage5 | optimized_feeder_routes | solutions.csv | HiGHS matched enumeration | Verified | Optimal within catalogue |
| R18 | Up to three sites | Explicit intervention constraint | stage5 | optimized_feeder_stops | solutions.csv | Valid budgets 0–3 | Verified | A budget need not be filled |
| R19 | Count residents once | Unique coverage cell IDs with ward-share weights | stage4, stage5 | newly_covered_population | coverage_matrix.csv | Independent coverage reconstruction | Verified | Fractional modelled residents |
| R20 | Compare three scenarios | Shared denominator and constraints | stage6 | scenario_demand | scenario_comparison.csv | Spatial and HTML reconciliation | Verified | Potential access estimate |
| R21 | Distance and weight sensitivity | 12 threshold pairs, four weights and 24 route settings | stage6 | scenario_demand | sensitivity CSVs | Reference reproduction and monotonicity | Verified | Fixed route catalogue |
| R22 | Accuracy assessment | Geometry, GTFS, snapping and same-network rechecks | stage6 | validation_samples, walking_checks | quality.json | Ten implementation comparisons | Partial | No independent position or distance error |
| R23 | Targeted field verification | 14 georeferenced tasks and observation importer | stage6, ingest_field | validation_samples | field_metrics.json | Blank and test-fixture ingestion | Pending | Zero visits, no measured accuracy |
| R24 | Interactive scenario map | Offline Leaflet controls and matching population panels | stage7_web | simplified publication copies | TransitGap.html | Browser and data consistency checks | Verified | Bus shapes rendered as corridor overlay |
| R25 | Reproducible spatial database | Versioned code, GeoPackages, settings and QGIS layouts | run_reference.sh, stage7, final_results | four analysis GeoPackages | manifest and final results | Relocated QGIS test and staged rebuild | Verified with pinned cached inputs | Cold rebuild requires separately acquired input extract and licences |
