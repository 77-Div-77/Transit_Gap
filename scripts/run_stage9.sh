#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1
/usr/bin/python3 scripts/stage6.py --export
for b in 300 400 500; do /usr/bin/python3 scripts/stage5.py "$b"; done
/usr/bin/python3 scripts/audit9.py
/usr/bin/python3 scripts/review_project.py
/usr/bin/python3 tests/stage7_check.py
/usr/bin/python3 tests/stage9_check.py
