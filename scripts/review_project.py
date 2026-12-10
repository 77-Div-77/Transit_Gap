"""Add review layers without changing publication layouts."""
import os
os.environ['QT_QPA_PLATFORM']='offscreen'
from pathlib import Path
from qgis.core import *
app=QgsApplication([],False)
app.initQgis()
p=QgsProject.instance()
target=str(Path('qgis/TransitGap_Bengaluru.qgz').resolve())
assert p.read(target)
group=p.layerTreeRoot().children()[13]
for name,source,field,colors in [
    ('Unresolved metro access (%)','Stage4.gpkg|layername=ward_accessibility_statistics','combined_unknown_pct',['#F8FAFB','#EDCB87','#D6A044','#C65A45','#102D3D']),
    ('Directed trials (field checks pending)','Review.gpkg|layername=directed_trials','path',[])]:
    for old in p.mapLayersByName(name):p.removeMapLayer(old)
    layer=QgsVectorLayer(str(Path('data/processed').resolve()/source),name,'ogr')
    assert layer.isValid() and layer.fields().indexOf(field)>=0
    if colors:
        ranges=[QgsRendererRange(j*20,j*20+20,QgsFillSymbol.createSimple({'color':c,'outline_width':'0.07'}),f'{j*20}–{j*20+20}%') for j,c in enumerate(colors)]
        layer.setRenderer(QgsGraduatedSymbolRenderer(field,ranges))
    else:
        cats=[]
        for k in sorted(layer.uniqueValues(layer.fields().indexOf(field))):
            color='#14877D' if 'inbound' in k else '#7652A8' if 'return' in k else '#D6A044'
            cats.append(QgsRendererCategory(k,QgsLineSymbol.createSimple({'color':color,'width':'0.9'}),k))
        layer.setRenderer(QgsCategorizedSymbolRenderer(field,cats))
    layer.setDisplayExpression('"'+field+'"')
    p.addMapLayer(layer,False)
    group.insertLayer(0,layer).setItemVisibilityChecked(False)
assert p.write()
import zipfile
target=Path('qgis/TransitGap_Bengaluru.qgz').absolute()
assert p.write(str(target))
tmp=target.with_suffix('.tmp')
with zipfile.ZipFile(target) as z,zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED) as dest:
    for n in z.namelist():
        data=z.read(n)
        if n.endswith('.qgs'):
            data=data.replace(str(Path('data/processed').absolute()).encode(),b'../data/processed')
            assert b'/workspace/' not in data
        dest.writestr(n,data)
tmp.replace(target)
