#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export QT_QPA_PLATFORM=offscreen
mkdir -p maps/stage4 results/{figures,tables,validation}
for script in stage4_routes stage4 stage4_project stage4_charts; do
  /usr/bin/python3 "scripts/$script.py"
done
pdfunite maps/stage4/0[1-6]*.pdf results/figures/0[789]*.pdf results/Stage4_Atlas.tmp.pdf
mv results/Stage4_Atlas{.tmp,}.pdf
/usr/bin/python3 tests/stage4_check.py
