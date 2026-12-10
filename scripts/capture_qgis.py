"""Run with qgis --project qgis/TransitGap_Bengaluru.qgz --code scripts/capture_qgis.py."""
from pathlib import Path
from qgis.utils import iface
from qgis.PyQt.QtCore import QTimer
from qgis.PyQt.QtWidgets import QApplication

def capture():
    canvas = iface.mapCanvas()
    if canvas.isDrawing():
        QTimer.singleShot(500, capture)
        return
    output = Path("screenshots/01_qgis_data_integration.png")
    output.parent.mkdir(exist_ok=True)
    if iface.mainWindow().grab().save(str(output)):
        QApplication.instance().quit()

iface.mainWindow().resize(1536, 960)
QTimer.singleShot(8000, capture)
