import os
os.environ['QT_QPA_PLATFORM']='offscreen'
from qgis.core import *
from qgis.PyQt.QtGui import QColor
from pathlib import Path
app=QgsApplication([],False);app.initQgis();p=QgsProject.instance();p.setCrs(QgsCoordinateReferenceSystem('EPSG:32643'));p.setFilePathStorage(Qgis.FilePathType.Relative)
path=str(Path('qgis/TransitGap_Stage1.qgz').resolve());p.setFileName(path)
for name,color,size,visible in [('population','#999999',0,False),('buffer_2km','#d6e2e3',0,False),('city','#edf2f4',0,False),('wards','#e5efef',0,True),('corporations','#246075',0,True),('roads','#999999',.1,False),('controls','#674456',1,False),('bus_stops','#21887f',.7,True),('metro_lines','#433294',.7,True),('osm_gates','#5a3426',1,False),('entrances','#d27221',1,False),('stations','#bc4317',1.7,True)]:
 if name=='population':
  if not Path('data/raw/worldpop_window.tif').exists():continue
  l=QgsRasterLayer(str(Path('data/raw/worldpop_window.tif').resolve()),'WorldPop 2025 • native counts')
 else:
  l=QgsVectorLayer(str(Path('data/processed/study.gpkg').resolve())+'|layername='+name,name,'ogr');assert l.isValid()
  s=l.renderer().symbol();s.setColor(QColor(color))
  if l.geometryType()==Qgis.GeometryType.Point:s.setSize(size)
  elif l.geometryType()==Qgis.GeometryType.Line:s.setWidth(size)
  else:
   s.symbolLayer(0).setStrokeWidth(.45 if name=='corporations' else .08);s.symbolLayer(0).setStrokeColor(QColor('#296078' if name=='corporations' else '#a2babb'))
   if name=='corporations':s.setColor(QColor('transparent'))
  if name=='city':ext=l.extent();ext.scale(1.11)
 p.addMapLayer(l);p.layerTreeRoot().findLayer(l.id()).setItemVisibilityChecked(visible)
p.viewSettings().setDefaultViewExtent(QgsReferencedRectangle(ext,p.crs()));assert p.write(path);p.clear();assert p.read(path) and all(l.isValid() for l in p.mapLayers().values());print(len(p.mapLayers()),'layers reloaded')
