#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export QT_QPA_PLATFORM=offscreen
mkdir -p docs data/raw data/processed data/metadata qgis results/validation results/tables
for step in acquire gtfs spatial network topology coverage population audit project report; do
 /usr/bin/python3 "scripts/$step.py"
done
/usr/bin/python3 tests/check.py
