# Reproduce TransitGap Bengaluru

## Inspect on Windows or Linux

Extract the whole ZIP to a short local path, such as C:\GIS\TransitGap. Start QGIS Desktop 3.40 or later and open qgis/TransitGap_Bengaluru.qgz. Leave the qgis and data folders together. Use projected EPSG:32643 layers for distance analysis. The population raster deliberately uses its native CRS. The stage projects preserve older layouts. For the browser, open demo/TransitGap.html directly. The single HTML embeds data and Leaflet and uses no tile server.

| Folder | Contents |
|---|---|
| config | Reference thresholds, weights, route limits and input configuration |
| data/processed | Source-derived GeoPackages, city raster and projected graph arrays |
| data/raw and data/metadata | Pinned feeds, native crop, source hashes and attribution |
| scripts, src and tests | Acquisition, run scripts, graph code and validation |
| results | Stage exports, scenario tables, checks and reconciled final JSON/CSV |
| qgis and maps | Editable project, layer styles, 300 dpi exports and atlases |
| docs and presentation | Methods, report, instructions, deck, notes and Gamma prompts |

## Windows execution

Use QGIS Desktop directly for opening projects, screenshots and exporting editable layouts. For the fully tested processing workflow, use WSL with Debian 13. On Windows run `wsl --install -d Debian` in an administrator terminal if needed, then verify the Debian release inside WSL. Copy the extracted folder into your Linux home to improve performance. To call PyQGIS interactively from Windows, use the Python interpreter bundled with the QGIS installation through its OSGeo4W shell or launcher. Confirm `from qgis.core import QgsApplication` works in that environment. A generic pip install of QGIS does not provide the native libraries. Native Windows pipeline execution has not been tested.

## Linux and WSL dependencies

Use Debian 13 with system Python and QGIS. Install `qgis python3-qgis python3-gdal python3-numpy python3-scipy python3-matplotlib python3-pil libjs-leaflet poppler-utils` from the distribution. Use `/usr/bin/python3` for processing. Keep a separate Python environment for python-docx if you reauthor the report. Use the Artifact Tool Node runtime for the editable slide build and LibreOffice to render the Office documents. See results/final_execution.md for actual versions.

## Run in a separate extracted working copy

Close QGIS and retain the delivered ZIP. Stage builders replace derived files. A working copy isolates published outputs and field records. Keep the pinned source files unchanged.

- Prepared run including preprocessing. Run `bash scripts/run_reference.sh prepared` using study.gpkg, the native window and the pinned feeds. This rebuilds Stages 2–7.
- Start at Stage 3 when TransitGap.gpkg and graph arrays are available. Run `bash scripts/run_reference.sh network`.
- Cold acquisition. Retrieve the archived team commit and the original BBBike extract described in docs/DATA_SOURCES.md and the project README. Place them in data/raw and run `bash scripts/run_reference.sh raw`. The national WorldPop file is unnecessary when the pinned city crop is available. See data/metadata/files.csv for hashes. Use the pinned URLs and versions, not a newer feed.
- Reproduce only the reference optimization. Run `bash scripts/run_stage5.sh` with Stage 4 inputs present. The checks use a fixed reference fixture. For reference validation, run the corresponding stage check immediately after each stage. Historical Stage 2 and 3 checks expect their stage project before the publication build replaces it. To verify the final project run `/usr/bin/python3 tests/stage7_check.py` and `/usr/bin/python3 scripts/final_results.py`.
- Regenerate layouts and HTML from Stage 6. Run `bash scripts/run_stage7.sh`. If the earlier scripts were rerun with different inputs, verify every publication caption and conclusion against the new outputs.

## Configuration and licensing

Edit config/project.json in an experiments copy. Walking and transfer cutoffs affect Stage 3 onward. Stage 4 uses stage4.weights, where the three values must sum to one. Stage 5 uses stage5.length and stage5.ratio for route-length and circuity limits. Stage 6 contains explicit reference sensitivity grids, Stage 7 uses reference publication captions, and test fixtures hold reference counts. A scientifically different scenario requires reviewing those values and labels as well. The time of day and frequency were not independently established.

Preserve the attached provider notices, especially the Vonter GTFS ODbL and OpenStreetMap ODbL attribution. WorldPop 2025 is identified by the pinned constrained product and crop. The Bengaluru Votes source repository includes an MIT notice, and the government-derived ward geometry has separate underlying rights. Keep the derived delivery for coursework review and confirm those terms and the WorldPop product terms before further redistribution. The original team archive, national raster, raw street extract and timetable images are excluded. The report cites the pinned timetable mirror for inspection. Older stage PNGs are regenerated by their stage scripts. The final 12 map sheets are included in PNG and PDF. See docs/DATA_SOURCES.md and data/metadata/source_manifest.csv for acquisition and rights details.
