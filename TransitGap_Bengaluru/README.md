# Stage 4 | Multimodal accessibility

Open qgis/TransitGap_Stage4.qgz from the fully extracted Stage 4 package. Keep data/processed beside the other project folders. See [findings](docs/STAGE4_REPORT.md) and [methods](docs/STAGE4_METHODOLOGY.md). The atlas is results/Stage4_Atlas.pdf. Git tracks the project definition, code and summary tables. The portable ZIP also includes the large spatial databases and exports.

To rebuild from the completed Stage 3 project, install python3-scipy, python3-matplotlib and poppler-utils alongside the dependencies below. Close QGIS and run bash scripts/run_stage4.sh here. To check existing outputs run /usr/bin/python3 tests/stage4_check.py.

# Stages 1–3

The rerun integrates the team’s project, a verified BBBike OpenStreetMap GeoPackage, dated BMTC and Namma Metro GTFS feeds and WorldPop 2025. The study uses EPSG:32643 and covers 369 wards.

| Contents | Location |
|---|---|
| Findings and limitations | [Stage 3 report](docs/STAGE3_REPORT.md) |
| City, ward and station results | [Result tables](results/tables) |
| Map previews | [QGIS exports](maps/previews) |
| Data provenance and input hashes | [GitHub baseline](docs/GITHUB_BASELINE.md) and [source manifest](data/metadata/source_manifest.csv) |
| Validation | [Check results](results/validation) and [tests](tests) |

## Open the editable QGIS project

The companion **TransitGap_Stages1-3_Rerun.zip** distributed with the project handover includes the integrated GeoPackage, network arrays, rasters, complete evidence tables and full-resolution PDF and PNG maps. Extract it and open `qgis/TransitGap_Bengaluru.qgz` in QGIS. Keep `data` and `qgis` beside each other.

This repository includes the editable QGIS project definitions. Their referenced layers open after a rebuild or with the data from the companion archive. The integrated GeoPackage and original BBBike extract each exceed GitHub’s per-file limit.

## Reproduce from source

The pipeline was verified on Debian 13 with QGIS 3.40.6, GDAL 3.10.3, system Python 3.13, NumPy 2.2.4 and SciPy 1.15.3. Install QGIS and the corresponding system Python bindings. Run these commands from this directory and close QGIS Desktop before rebuilding.

Create a copy of the baseline tracked files and put the team-supplied `planet_77.126,12.636_78.149,13.340.gpkg` in `data/raw/`. The acquisition step verifies it against the pinned GitHub checksum. The pipeline obtains the pinned GTFS and ward sources and downloads the national WorldPop TIFF if the native-grid subset or a local `india.tif` is unavailable.

```bash
git archive --format=zip 2eead3f68ca22cb3f8c8be16e8cfe51e3fc88f3f > data/raw/Transit_Gap_GitHub.zip
bash scripts/run.sh
bash scripts/run_stage2.sh
bash scripts/run_stage3.sh
```

If the checkout is shallow, fetch full history with `git fetch --unshallow origin` before archiving. Stage 3 produces modelled access and transfer eligibility. The proposal’s feeder optimization and field verification are later stages.
