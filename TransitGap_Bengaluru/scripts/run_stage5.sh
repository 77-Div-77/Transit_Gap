#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
/usr/bin/python3 scripts/stage5.py
/usr/bin/python3 scripts/stage5_maps.py
/usr/bin/python3 tests/stage5_check.py
