#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export QT_QPA_PLATFORM=offscreen
export OGR_SQLITE_JOURNAL=DELETE
mkdir -p maps
/usr/bin/python3 scripts/stage3.py
/usr/bin/python3 scripts/stage3_project.py
/usr/bin/python3 tests/stage3_check.py
/usr/bin/python3 scripts/stage3_report.py
