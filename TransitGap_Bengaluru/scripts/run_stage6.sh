#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
/usr/bin/python3 tests/stage5_check.py
/usr/bin/python3 scripts/stage6.py
/usr/bin/python3 scripts/ingest_field.py results/stage6/field_verification_checklist.csv results/stage6/field
/usr/bin/python3 scripts/stage6_figures.py
/usr/bin/python3 tests/stage6_check.py
