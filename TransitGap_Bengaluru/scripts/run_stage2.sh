#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export QT_QPA_PLATFORM=offscreen
export OGR_SQLITE_JOURNAL=DELETE
mkdir -p maps
/usr/bin/python3 scripts/stage2.py
/usr/bin/python3 scripts/stage2_project.py
/usr/bin/python3 tests/stage2_check.py
