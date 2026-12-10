# Final submission audit · 10 December 2026

Main matched 55daefe99f8e2f9c12154b3c14af45a3729a70af. The previous handover remains the reference. The 21-entry upload contains documents and HTML only. Use the new full ZIP for data. The team GIS PROJECT directory is untouched.

## Acceptance

Stage 5 and 6 calculations ran in an isolated copy. The first checks stopped at missing historical stage PNGs. Regenerating both atlases restored the assets and both checks passed. Stage 5 checked 323 links, 555 paths and 37 newly covered cells. Stage 6 checked three scenarios, eight budget records, twelve threshold pairs, four weights and 24 constraint pairs. A second Stage 6 replay preserved all original field IDs. The test fixture is excluded from field evidence. Tests also ran actual two-stop, zero-budget and one-metre route-limit configurations. Empty option, empty site and zero-weight cases return zero.

The separate enumeration in scripts/audit9.py rechecked every feasible set and ward/corporation totals. See results/validation/comparison.csv. The final tables and HTML retain the reference metrics. The offline WebEngine run passed baseline, F156 (27 cells) and F548 (37 cells), overlays, ward and station details and selected stop popups. The updated project has 69 entries, 14 groups, 10 themes, two bookmarks and 12 layouts. Group 13 adds an unresolved-share layer and directed trials. Use the Identify tool to inspect individual trial paths. The original map exports remain unchanged.

## Reproduction

In a fresh working copy of the full handover, run `bash scripts/run_stage9.sh` in the documented Debian environment. It reads the reference layers and rebuilds the diagnostic CSVs, PNGs, Review.gpkg and QGIS project. Run the Stage 5 and 6 publication scripts only on a separate copy to preserve timing values. Run stage 9 after rebuilding stage 7. The historical Stage 3 score is preliminary. Only Stage 4 W/S/T is used for the reported index. Reference publication figures and acceptance tests are fixed to the dated scenario. Use scripts/stage5.py and scripts/stage6.py for numerical experiments after rebuilding all affected upstream layers. Custom budgets require new presentation labels.

## Field plan

Copy results/validation/field_team.csv. Open start_link and end_link in a browser. Keep sample IDs and coordinate columns intact. Start with V01–03 and V05, then V04 and V06–08. The proposed division can be changed locally.

- Divyanshu covers V01–03 south to north. At C0448 and C0093 check turning space, signed restrictions and the opposite curb. At C0114 check the MF-4A loop reversal.
- Punith covers V04–08. At V05 start at the modelled SAP Labs node, inspect legal layover space and walk to Kundalahalli gate B. Check each subsequent transfer separately.
- Avi covers V09–11, including a short straight-line trip with a large detour. Harsh covers V12–14, including the gate approaches.

Work from public space. Record public pedestrian crossings, missing links, steps, obstructions and active boarding side. Measure each complete walk by GPS track or distance wheel. Mark estimates separately. If a cell centre is inaccessible, report the offset and mark the result INCONCLUSIVE. Never attempt a vehicle turn. Obtain operator review of the swept path and road permissions. Photograph approach, curb and signs using sample ID and date, avoiding identifiable people. Keep photos and observations private.

Use ISO date, observer, observed, observed_access (yes/no), distance_m and distance_method (measured/estimated). Mark VERIFIED only after inspection. Leave other rows NOT VERIFIED. Run `/usr/bin/python3 scripts/ingest_field.py completed.csv results/local_survey`. No independent survey coordinates, measured walks or field records were supplied. See the final report for uncertainty and route evidence.

## Classroom

Slides take 16:30, the demo takes 2:00 and transitions take 0:30. Keep one minute in reserve. Fill in the group number and use docs/DEMO_GUIDE.md for the two real Desktop captures. The headless QGIS project and layout checks succeeded. The display server could not create a local socket. No Desktop screenshot is claimed.
