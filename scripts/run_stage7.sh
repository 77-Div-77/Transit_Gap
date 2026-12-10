#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p maps/final presentation demo results/stage7 qgis/styles
/usr/bin/python3 scripts/stage7.py
/usr/bin/python3 scripts/stage7_web.py
/usr/bin/python3 tests/stage7_check.py
pdfunite maps/final/*.pdf maps/Stage7_Atlas.pdf
/usr/bin/python3 - <<'PY'
from zipfile import ZipFile,ZIP_DEFLATED
from pathlib import Path
for name,paths in [('demo/TransitGap_offline.zip',[Path('demo/TransitGap.html')]),('qgis/Stage7_styles.zip',sorted(Path('qgis/styles').glob('*.qml')))]:
    with ZipFile(name,'w',ZIP_DEFLATED,compresslevel=9) as z:
        for p in paths:z.write(p,p.name)
PY
