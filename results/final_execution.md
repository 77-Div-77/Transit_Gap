# Independent final execution · 9 December 2026

Tested with Debian 13 system Python 3.13.5, QGIS 3.40.6-Bratislava, GDAL 3.10.3, NumPy 2.2.4 and SciPy 1.15.3. QGIS layout rendering used the offscreen platform. The Qt WebEngine test used a local file, no network requests, and checked three scenario panels, layers, popups, 27 and 37 newly covered cells, and gain sums. The 15-slide deck and five-page report were rendered in LibreOffice and reviewed visually.

| Operation | Outcome | Wall time |
|---|---|---:|
| Stage 1 cached input integrity | Passed on the packaged input snapshot | — |
| Stage 1 replay with cached feeds, source extract and team archive | Source checksum, all derived data, report, and four groups of assertions passed across the replay and reporting retry | About 59 s preprocessing and audit, plus reporting/check retry |
| Stage 2 preprocessing | Passed geometry, route relationships, conservation and portability | 150.045 s |
| Stage 3 access | Passed snapping, direction, coverage, route witnesses and layouts | 80.529 s |
| Stage 4 normalization and population | Passed complete cell and boundary reconciliations | 63.572 s |
| Stage 5 optimization | Passed directed route and unique coverage checks | 17.958 s |
| Stage 6 scenario and constraints | Passed scenario, sensitivity and importer checks | 27.586 s |
| Stage 7 publication | Passed 67 layers, 12 layouts and cross-format agreement | 27.377 s |
| Reconciled release | Ward/corporation/station tables, solver and browser matched. The prepared-input rebuild reproduced final results at five decimal places excluding runtime measurements. | — |

The separate Stage 1 replay first lacked the WorldPop provenance JSON, then lacked the docs directory. The final instructions require the pinned metadata and the runner creates docs. Source acquisition reused cached inputs, so upstream first-time downloads were not repeated. Native Windows execution was not exercised. An older team project gave a version warning, while the rebuilt publication project opened in the tested QGIS version. QGIS image exports emitted a driver update warning. All required final PNG and PDF files passed dimension and review checks.

## Reference parameters

The model uses EPSG:32643, bus/metro/transfer cutoffs of 400/800/400 m, snap limits of 75 m for demand and 45 m for stops and gates, a 2 km network search, equal W/S/T weights, three possible stops, one inbound route, a 7,500 m cap and a 1.8 circuity cap. Config and per-run sensitivity grids are in the project. Field evidence remains 0 of 14 visits. The authentic desktop screenshot slots are pending.
