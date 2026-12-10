# TransitGap Bengaluru • Stage 1
IIIT Bangalore • Punith M Reddy, Avi Mathur, Harsh Kumar and Divyanshu Ghosh

Extract the entire ZIP before opening **qgis/TransitGap_Bengaluru.qgz**. Keep the folders together. The QGIS project reads data/processed/study.gpkg and the native population window. It needs no web connection. Review docs/STAGE1_REPORT.md and docs/KNOWN_LIMITATIONS.md first.

## Reproduce
On Debian 13 install the system packages listed in requirements.txt. From the project root run the following commands.

    /usr/bin/python3 tests/check.py
    bash scripts/run.sh

The first command verifies the packaged files. The second rebuilds generated outputs in place. Close QGIS first and use a fresh copy if retaining manual edits. Allow about 2 GB free for the nested cache and temporary outputs. Run scripts/acquire.py alone to expand team files and check the original BBBike checksum. All raw archives and the native raster window are included. If the latter is missing, scripts/population.py accepts a national TIFF path or downloads a temporary India file. The original raw GIS PROJECT.zip must be retained. scripts/probe.py is an optional network diagnostic. scripts/package.py packages a fresh build and extracts a test copy into a sibling relocation folder.

## Locate evidence
- data/metadata/source_manifest.csv lists layers and tables. files.csv covers hashes, including auxiliary files.
- results/tables contains schema comparisons, extent checks and junction candidates. results/validation contains detailed JSON checks.
- docs/DATA_SOURCES.md lists gazettes, licences and sources. docs/METHODOLOGY.md explains the keys, topology and limits.
- The source archive preserves all three previous layouts, regional rasters and the old project. They describe earlier geography.
