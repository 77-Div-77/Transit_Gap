"""Run inside QGIS Desktop's Python console with the final project open."""
from pathlib import Path
from qgis.core import QgsProject
from qgis.PyQt.QtCore import QTimer
from qgis.utils import iface
proj=QgsProject.instance()
folder=Path(proj.fileName()).parent.parent/'presentation'
folder.mkdir(exist_ok=True)
canvas=iface.mapCanvas()
root=proj.layerTreeRoot()
model=iface.layerTreeView().layerTreeModel()
tasks=[('01 Integrated transport','01_qgis_data_integration.png',[1,2,3]),('02 Bus walks','02_qgis_accessibility_analysis.png',[6])]
def take_next():
    if not tasks:
        print('Screenshots saved in',folder)
        return
    theme,filename,expand=tasks.pop(0)
    proj.mapThemeCollection().applyTheme(theme,root,model)
    for i,g in enumerate(root.children()):g.setExpanded(i in expand)
    bm=next(b for b in proj.bookmarkManager().bookmarks() if b.name()=='Greater Bengaluru')
    canvas.setExtent(bm.extent())
    canvas.refresh()
    def grab():
        if canvas.isDrawing():
            QTimer.singleShot(500,grab)
            return
        assert iface.mainWindow().grab().save(str(folder/filename))
        QTimer.singleShot(800,take_next)
    QTimer.singleShot(4500,grab)
QTimer.singleShot(4500,take_next)
