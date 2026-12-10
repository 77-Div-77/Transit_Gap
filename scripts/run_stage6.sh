#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if ! /usr/bin/python3 -c 'import csv,sys,json; rows=list(csv.DictReader(open("results/stage5/solutions.csv"))); sys.exit(not rows[-2]["selected"] or json.load(open("config/project.json"))["max_stops"]!=3)'; then
    echo "No intervention or non-publication budget. See solutions.csv. Reference figures skipped."
    exit 0
fi
/usr/bin/python3 tests/stage5_check.py
/usr/bin/python3 scripts/stage6.py
/usr/bin/python3 scripts/ingest_field.py results/stage6/field_verification_checklist.csv results/stage6/field
/usr/bin/python3 scripts/stage6_figures.py
/usr/bin/python3 tests/stage6_check.py
