# TransitGap Bengaluru
## Initial audit • 8 December 2026
IIIT Bangalore • Punith M Reddy, Avi Mathur, Harsh Kumar and Divyanshu Ghosh

**Stage 1 awaits authorization.** Stages 1–8 remain unstarted. Read the complete proposal and master instructions, including the 15-slide, 20-minute brief. Inspected an extracted copy of GIS PROJECT.zip without saving changes to the master. The SharePoint shortcut timed out. Any additional course instructions there remain unreviewed.

## Existing evidence
The archive contains 50 standalone GeoPackages, nine TIFFs including regional variants, two Kundalahalli distance CSVs, a nested OSM archive, one QGIS project and three layouts with PNG and PDF exports covering priority, bus access and uncovered population. No scripts or notebooks were found. Counts below describe supplied records, not verified service or coverage.

| Evidence | Inspection | Required check |
|---|---|---|
| wards_projected, wards_fixed, combined accessibility and priority layers | 368 records each. Regional counts are Central 63, North 72, East 50, South 72 and West 111. | Team plan totals 369 with West 112. Compare IDs and boundary vintage with the GBA notification before changing the denominator. |
| BMTC_Routes_Bengaluru and BMTC_Stops_Bengaluru_v2 | 7,977 route records and 4,638 stop records. Direction and stop lists exist on routes. | Establish source date, ordered stop linkage and continuity before assigning metro connections. Verify frequency separately or omit it. |
| Bengaluru_Pedestrian_Network_32643 | 265,518 features | Check topology, crossings, legal access and snapping before routing. |
| Regional rasters and ranking | Existing bus statistics include 200, 400, 600 and 800 m fields. | Check raster counts, alignment, NoData, overlaps and totals. Existing bus results do not establish metro access. |

## Environment and portability
PyQGIS 3.40.6 opened TransitGap_Master.qgz in EPSG:32643. It was saved in 3.44.15. Use a copy and check layout compatibility. Of 78 layer references, 72 loaded. Missing raw paths cover WorldPop India 2025, OSM lines and multilinestrings, BMTC routes and stops, and GBA wards. Recover 01_Raw_Data or verify equivalent sources and relink relatively. Check the nested OSM GeoPackage first.

GDAL/OGR and qgis_process are available. Confirmed native:fixgeometries, native:buffer, native:serviceareafromlayer and native:zonalstatisticsfb. System Python loads QGIS. Separate Python 3.12.16 has NumPy, pandas, SciPy and Matplotlib. Additional routing and geospatial dependencies need verification before pinning. Headless loading succeeded. GUI screenshots remain unverified.

## Outstanding proposal evidence
- Integration is partial. Obtain dated operational BMRCL stations, lines and entrance evidence. No dedicated verified metro layer or field log was identified. Keep unresolved connections unknown.
- Walking and index work remains unvalidated. Compare 400 m bus and 800 m metro buffers with network paths. Justify a separate transfer limit. Keep population weights separate from normalized scores and count each resident once.
- Pilot selection and optimization remain pending. Check safe boarding, road access, route continuity and detour limits. Compare baseline, heuristic and up to three optimized stops on identical demand and constraints.
- Sensitivity tests, field verification, interactive scenarios, report, presentation and portable package checks remain pending. Collect dated observations for sampled connections before claiming field validation.
