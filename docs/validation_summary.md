# Stage 6 validation and team field plan

**Field status — NOT VERIFIED.** No independent surveyed coordinates, measured walks or physical visits were available. The following checks describe internal consistency. No field accuracy percentage can be reported.

## Desktop audit

| Check | Evidence | Interpretation |
|---|---|---|
| Active bus locations | 5,100 of 5,160 match within 45 m. Median offset 2.44 m, 95th percentile 11.31 m among matches | 60 unmatched. One repeated point geometry may represent distinct services. |
| Operational metro | 88 stations, seven without gates. 234 of 235 gates match. Median offset 0.34 m, 95th percentile 14.28 m | Gate to parent station separation has median 51.92 m and 95th percentile 149.89 m across 235 entrances. Neither statistic measures survey error. |
| Geometry | No invalid geometries in the active stop, station, gate and 369 ward layers. No repeated binary geometry in the latter three | Exact geometry equality will miss near-duplicates. |
| Ward area | Summed area exceeds the dissolved boundary by 0.055 m² | A small aggregate residual cannot rule out offsetting local errors. Stage 4 also checked fractional population conservation. |
| GTFS references | 266,712 route visits, zero missing stop or pattern keys | Referential completeness does not establish actual operation. |
| Pedestrian graph | 5,510 recorded components. Largest contains 535,845 of 593,679 nodes. 12,275 of 86,978 demand points lack a snap | A component or snap alone does not prove a usable crossing. |
| Route continuity | First four distinct witness patterns in source order at each of three Kundalahalli transfer stops | All 12 matched direction, boarding before alighting, entrance association and the 100 m shape tolerance. See pattern_checks.csv. |
| Feeder paths | Stage 5 tests reconstructed all 555 directed paths and 323 reference coverage links. Both three-stop selections terminate at the SAP Labs transfer area | Length, circuity, continuity and unique coverage pass. A mapped route does not grant operating approval. |

The source is WorldPop 2025 constrained 100 m population counts, India R2025A v1. See data/metadata/worldpop.json for the national checksum and exact native window. The population year differs from the December 2026 service snapshot. Census counts, time-specific ridership, verified trip frequencies and independent survey controls are unavailable.

## Path sample and inspection

The sample covers all four distinct proposed sites across both methods, their shared feeder terminal, three gate B transfers and six positive-population origins. For each mode select the nearest routed distance below and above its cutoff, then the remaining over-limit case with the smallest straight-to-network ratio among nearby origins. Ties follow cell order. The ten walks use an independent forward heap search on the same OSM graph and connectors. Trace lengths agree with stored distances to within 0.001 m. Mean absolute difference is 0.000022 m and all ten threshold decisions agree. This tests implementation and rounding only.

- V05 and V06 start about 17 m apart, yet their walks are 260 m and 176 m. Check which road side and crossing are actually usable.
- V07 is only 72 m from gate B in a straight line. The mapped route is 453 m. Check median barriers and omitted crossings.
- V09 and V10 are 395.6 m and 401.7 m. Their origin connectors are about 32 m and 29 m. A small change in start or crossing could flip a classification.
- V11 has a 130 m straight line and an 832 m walk. V14 has a 498 m straight line and a 1,187 m walk. Check gated streets and disconnected paths.
- V12 and V13 walk 792.4 and 808.0 m. Confirm the specified gates are open. No arithmetic discrepancy establishes whether mapped barriers exist on site.

## Fieldwork in priority order

Use page 9 of the atlas and field_verification_checklist.csv. Coordinates are WGS84 longitude and latitude. Work in pairs in daylight from public areas. One person navigates and one records. Never enter private land or attempt an unsafe crossing.

1. Visit V01–V03 in feeder order, then V04. Photograph curb space, crossing access and signs from public viewpoints. Record road width constraints, stopping restrictions, visibility and whether a vehicle can approach and leave. Refer turning, layover and return operations to BMTC for review.
2. Walk V05–V08 separately to KDNH_B. Preserve each start and gate. Document barriers, actual boarding side, legal crossings, detours and gate opening. Verify the SAP Labs and I Gate stop IDs against signage.
3. Walk V09–V11 to the named bus IDs and V12–V14 to the specified metro gates. Use a GPS track or measured route. Record any origin shift, wait or obstruction. If the intended route cannot be evaluated mark it INCONCLUSIVE. Do not substitute a different gate without documenting it.

Keep the blank template unchanged. Save a separate UTF-8 CSV. Enter observed condition, observer, ISO date, barriers, boarding, road access, notes and a photo reference without personal details. Mark outcome VERIFIED for a completed observation regardless of whether it agrees, INCONCLUSIVE for uncertain evidence or NOT VERIFIED for an unvisited site. For walks use observed_access yes/no for legal access within the stated threshold. Use distance_method measured or estimated and distance_m where available. Leave blocked distances empty.

Run from the project directory with a separate output directory so a rebuild preserves the survey.

```bash
/usr/bin/python3 scripts/ingest_field.py completed.csv results/local_survey
```

The importer joins by sample ID, rejects duplicates and unknown IDs, and writes field_results.csv and field_metrics.json. Only measured verified pairs enter MAE. Verified yes/no walks enter classification agreement. Site visits count toward completion only. Keep observers and evidence private.
