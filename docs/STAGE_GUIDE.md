# TransitGap Bengaluru · QGIS and reproduction guide

## Stage 9 · Submission review

[Audit and field assignments](../docs/STAGE9_REPORT.md) · [Results](../docs/FINAL_REPORT.md) · [Demo](../docs/DEMO_GUIDE.md) · [Coverage audit](../results/validation/comparison.csv)

Use **TransitGap_Bengaluru_Final.zip** supplied separately with the Stage 9 handover. Extract it completely and open **qgis/TransitGap_Bengaluru.qgz** or **demo/TransitGap.html**. The repository and presentation kit omit the large databases. For the 69-layer project run the checks in the audit guide. Later sections describe historical releases.

The reference optimum reproduced at 27.86% pilot coverage. F548 totals 11.39 km including a modelled return. Both return options need a turnaround check. All 14 field observations, independent positional and walking validation, two Desktop screenshots and the official group number remain outstanding.

## Final handover

Start with [the reproduction guide](../docs/REPRODUCIBILITY.md), [technical report source](../docs/FINAL_REPORT.md), and [requirements audit](../docs/FINAL_TRACEABILITY.md). The [final result table](../results/final_results.csv) and [JSON](../results/final_results.json) are reconciled against the spatial tables and scenario map. For the classroom see [speaker notes](../presentation/SPEAKER_NOTES.md), [Gamma A](../presentation/GAMMA_A.txt), [Gamma B](../presentation/GAMMA_B.txt) and [viva preparation](../docs/VIVA.md).

## Stage 7 · Start here

Extract **TransitGap_Stage7.zip** before opening `qgis/TransitGap_Bengaluru.qgz`. Keep the adjacent data directory intact. Use the [two-minute guide](../docs/DEMO_GUIDE.md) for the ten themes, two bookmarks and screenshot steps. The [Stage 7 report](../docs/STAGE7_REPORT.md) describes the 12 layouts, 15 exported styles and [validation](../results/stage7/validation.json).

Open `demo/TransitGap.html` locally or download and extract the [standalone demo](../demo/TransitGap_offline.zip). Compare 22.69%, 27.13% and 27.86% coverage. The fallback maps are in maps/final. Presentation slots 01 and 02 still need local QGIS Desktop screenshots. The analytical maps in slots 03–05 are ready.

Close QGIS and run `bash scripts/run_stage7.sh` from this folder with the complete Stage 6 data, Debian QGIS, python3-pil, libjs-leaflet and poppler-utils. The final build replaces the earlier project of the same name. Check it with `/usr/bin/python3 tests/stage7_check.py`. Use the Stage 6 project for the earlier 17 layouts.

## Stage 6 · Evaluation and validation

Extract **TransitGap_Stage6.zip** and open `qgis/TransitGap_Stage6.qgz` with the four GeoPackages together in `data/processed`. The project contains 61 layers. Read the [evaluation](../docs/STAGE6_REPORT.md), [atlas](../maps/stage6/Stage6_Atlas.pdf), [tables](../results/stage6) and [field plan](../docs/validation_summary.md). All 14 samples await observation.

With complete Stage 5 inputs and current code, run `bash scripts/run_stage6.sh` from this directory. Verify outputs with `/usr/bin/python3 tests/stage6_check.py`. Keep field observations in a separate copy of the [template](../results/stage6/field_verification_checklist.csv). Rebuilding regenerates the blank template.


## Stage 5 · Kundalahalli pilot

Extract **TransitGap_Stage5.zip** and open `qgis/TransitGap_Stage5.qgz`. The project has 58 layers. See the [pilot report](../docs/STAGE5_REPORT.md), [method](../docs/STAGE5_METHODOLOGY.md), [map atlas](../maps/stage5/Stage5_Atlas.pdf) and [result tables](../results/stage5). The three-stop proposal covers 2,381 additional residents under the model. It requires field verification.

From a complete Stage 4 package with the current scripts and config, close QGIS and run `bash scripts/run_stage5.sh` here. Use `/usr/bin/python3 tests/stage5_check.py` to verify existing results. Keep all three GeoPackages in data/processed. The portable archive includes the full spatial data.


## Open the Stage 4 handover

1. Extract **TransitGap_Stage4.zip** and enter the `TransitGap_Bengaluru` folder.
2. Open `qgis/TransitGap_Stage4.qgz`. Keep the `data` and `qgis` folders together so relative paths resolve.
3. Open `results/Stage4_Atlas.pdf` for six maps and three charts. The editable project includes 44 layers and 17 layouts across all completed stages.

GitHub contains the project definitions, scripts and summary tables. If QGIS reports missing layers, check for `data/processed/TransitGap.gpkg` and `data/processed/Stage4.gpkg`. Restore the full package or rebuild from source below.

## Rebuild from completed Stage 3 outputs

Use the Stage 3 data and raw BMTC feed with the current scripts and configuration. Install `python3-scipy`, `python3-matplotlib` and `poppler-utils` alongside the QGIS dependencies below. Close QGIS Desktop and run from this directory.

```bash
bash scripts/run_stage4.sh
```

The script rebuilds the layers, tables, maps and atlas, then runs validation. To check existing outputs without rebuilding, run `/usr/bin/python3 tests/stage4_check.py`. Compare with the [recorded validation results](../results/validation/stage4_checks.json).

## Interpret the outputs

The [index](../docs/STAGE4_METHODOLOGY.md) gives equal weight to walking, structural service availability and transfer convenience. The population-weighted mean of **0.541** covers the 65.37% of measured residents with complete scores. The [coverage results](../docs/STAGE4_REPORT.md) use all measured residents.

Stage 5 uses `underserved_demand` in `data/processed/Stage4.gpkg`. Count each `cell_id` once using `known_pop`. For rows with `snap_ok = 0`, verify a walking connection before crediting any benefit. See the [cluster table](../results/tables/underserved_clusters.csv) for geographic groupings.

## Earlier stages and reference data

The rerun integrates the team’s project, a verified BBBike OpenStreetMap GeoPackage, dated BMTC and Namma Metro GTFS feeds and WorldPop 2025. The study uses EPSG:32643 and covers 369 wards.

| Contents | Location |
|---|---|
| Findings and limitations | [Stage 3 report](../docs/STAGE3_REPORT.md) |
| City, ward and station results | [Result tables](../results/tables) |
| Map previews | [QGIS exports](../maps/previews) |
| Data provenance and input hashes | [GitHub baseline](../docs/GITHUB_BASELINE.md) and [source manifest](../data/metadata/source_manifest.csv) |
| Validation | [Check results](../results/validation) and [tests](../tests) |

### Open the earlier Stage 3 project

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
bash scripts/run_stage4.sh
bash scripts/run_stage5.sh
bash scripts/run_stage6.sh
bash scripts/run_stage7.sh
```

If the checkout is shallow, fetch full history with `git fetch --unshallow origin` before archiving.
