"""Check the relocated project and authoritative scenario records."""
import os,json,csv,zipfile,struct
from pathlib import Path
os.environ['QT_QPA_PLATFORM']='offscreen'
from qgis.core import *
app=QgsApplication([],False)
app.initQgis()
project=QgsProject.instance()
path=Path('qgis/TransitGap_Bengaluru.qgz').absolute()
assert project.read(str(path))
with zipfile.ZipFile(path) as z:
    xml=z.read(next(n for n in z.namelist() if n.endswith('.qgs')))
    assert b'/workspace/' not in xml
layers=list(project.mapLayers().values())
root=project.layerTreeRoot()
groups=[x.name() for x in root.children()]
themes=project.mapThemeCollection().mapThemes()
bookmarks=project.bookmarkManager().bookmarks()
layouts=project.layoutManager().layouts()
print(len(layers),groups,themes,len(bookmarks),len(layouts),flush=True)
assert len(layers)==len(root.findLayers())==(69 if project.mapLayersByName("Directed trials (field checks pending)") else 67) and len(groups)==14 and len(themes)==10 and len(bookmarks)==2 and len(layouts)==12
assert {n.layer().name() for n in root.findLayers() if n.isVisible()}=={'Five city corporations','GBA study area'}
for l in layers:
    assert l.isValid() and str(Path.cwd()) in l.source(),(l.name(),l.source())
    if isinstance(l,QgsVectorLayer) and l.isSpatial():
        assert l.renderer() and l.crs().authid()=='EPSG:32643'
        if isinstance(l.renderer(),QgsCategorizedSymbolRenderer):
            key=l.renderer().classAttribute()
            if key not in l.fields().names():
                expr=QgsExpression(key)
                assert not expr.hasParserError() and expr.referencedColumns()<=set(l.fields().names()),(l.name(),key)
for layout in layouts:
    maps=[i for i in layout.items() if isinstance(i,QgsLayoutItemMap)]
    assert maps and all(i.layers() and i.keepLayerSet() for i in maps)
    if len(maps)==2:assert abs(maps[0].scale()-maps[1].scale())<.01
    num=layout.name()[:2]
    for suffix in ['pdf','png']:
        file,=Path('maps/final').glob(num+'_*.'+suffix)
        assert file.stat().st_size>50000
        if suffix=='png':
            with file.open('rb') as stream:w,h=struct.unpack('>II',stream.read(24)[16:24])
            assert w>=3778 and h>=2125 and abs(w/h-16/9)<.002
html=Path('demo/TransitGap.html').read_text()
data=json.JSONDecoder().raw_decode(html.split('const data=',1)[1])[0]
with open('results/stage6/scenario_comparison.csv') as f:assert data['stats']==list(csv.DictReader(f))
assert len(data['wards']['features'])==369 and len(data['stations']['features'])==88 and len(data['stops'])==5160
for mode,row in zip(['heuristic','optimized'],data['stats'][1:]):
    cells=[f['properties'] for f in data['cells']['features'] if f['properties'][mode]]
    assert len({r['cell_id'] for r in cells})==len(cells) and abs(sum(r['population'] for r in cells)-float(row['gain']))<.001
    assert set(row['selected'].split())=={f['properties']['candidate'] for f in data[mode+'Stops']['features']}
result=dict(valid_layers=len(layers),groups=groups,themes=themes,bookmarks=[b.name() for b in bookmarks],layouts=sorted(l.name() for l in layouts),resolution=[w,h],relative=True,scenario_match=True,bus_patterns=data['bus']['features'])
Path('results/stage7/validation.json').write_text(json.dumps(result,indent=2)+'\n')
print('PASS')
