# Stage 2 • GIS preprocessing and database

The editable QGIS project uses EPSG:32643 and includes ten organized groups, five print layouts and a switchable WorldPop raster. The integrated GeoPackage contains indexed geometry layers and transit and population association tables. The Stage 1 report, source manifest and configuration establish the baseline date of 9 December 2026.

| Dataset | Before | After |
|---|---:|---:|
| GBA wards | 369 repaired in Stage 1 | 369 valid and uniquely keyed, including 7 multipart wards |
| Corporations | 5 | 5 |
| BMTC stops | 5,342 in Stage 1 buffer layer | 10,171 from full GTFS, with the same 5,342 flagged in-buffer |
| BMTC routes and patterns | 5,005 source routes | 8,657 direction, stop-sequence and shape patterns across 5,005 routes |
| Ordered pattern visits | 2,126,568 trip stop-times | 266,712 pattern-stop rows, plus 67,343 trip links |
| Metro corridors | 12 OSM relations including directions and short turns | 4 corridor geometries derived from source GTFS |
| Metro stations and entrances | 88 stations and 235 entrances | 88 stations and 235 parent-linked entrances |
| Walk graph | 586,328 vertices and 661,706 candidate segments | 593,679 vertices and 661,730 segments |
| Road network | 210,154 source highway ways in buffered envelope | 154,576 eligible road ways, 522,027 nodes and 582,677 segments |
| Population | 181,812 pixels in the native window | Same raster pixels and 86,978 positive-area demand cells |

## Decisions and unresolved items

- Five ward pairs overlap by more than 0.01 m² each. Their IDs and intersection areas are in stage2_build.json. The union contains one numerical hole smaller than 0.000001 m². No ward polygons were removed or shifted. The area allocation removes duplicate shares in ascending ward-key order and removes about 0.055 m² of overlapping allocation. Official polygon fidelity remains unverified.
- All stop IDs have coordinates and names. Three groups share exact coordinate strings. IDs and ordered references were preserved, since equal coordinates alone cannot distinguish separate boarding positions. GTFS contributed all pattern geometries. The source ZIP preserves complete departure records and calendars.
- Each metro corridor uses the longest valid trip shape in the baseline feed. Seven stations carry a point-proxy flag. Complete BMRCL and field confirmation of gates and operations remains pending. The Metro dataset retains the Stage 1 baseline scope.
- Area allocation assumes population is uniform within each native cell. The raster was copied with zero pixel changes. The cell totals inside GBA are about 6,048,447.28 known modelled residents. The independent direct city clip agrees to less than 0.000001 person. There are 16,694 cells shared by wards and 2,562 NoData cells intersecting the city. NoData population is stored as NULL. Cell centres and polygon allocation can produce different totals.
- Pedestrian and motor graphs join exact shared vertices at the same mapped level, screen access tags and split mapped barriers where access is uncertain. The walking graph keeps 5,510 weak components and the road graph keeps 3,710, with zero isolated vertices in either. Their largest components contain 535,845 and 452,933 vertices respectively. Node counts can rise when level and barrier separation splits vertices. Strong connectivity and turn restrictions are outside these counts. Conditional access, ramp links, untagged crossings, gate opening and vehicle dimensions need further checks. The road representation supports preliminary screening.
- Eight buffered bus stops are more than 100 m from the nearest pedestrian vertex. Nearest-vertex distances and station-to-line residuals are recorded in stage2_checks.json. These distances screen alignment and require interpretation before network snapping.
- The desktop app could not launch in this environment. The reproducible local capture procedure is in SCREENSHOT.md. The five PNGs and five PDFs are real QGIS layout exports.

## Checks

The automated checks cover GeoPackage integrity, coordinate units, feature validity, spatial indexes, route-stop references, population allocations and graph indices. The QGIS test reopens the project and its print layouts using relative data paths. Stage 2 is complete as a preprocessing baseline. Accessibility and feeder results require the subsequent stages.
