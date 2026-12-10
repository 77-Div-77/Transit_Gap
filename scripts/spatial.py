import os,json,csv,io,zipfile,collections
os.environ['QT_QPA_PLATFORM']='offscreen'
from qgis.core import *
from pathlib import Path
app=QgsApplication([],False);app.initQgis()
cfg=json.load(open('config/project.json'));out=Path(cfg['out']);db=str(out/'study.gpkg')
pr=QgsProject.instance();pr.read(str(next(Path('cache').rglob('*.qgz')).resolve()))
report=dict(qgis=Qgis.QGIS_VERSION,layouts=[i.name() for i in pr.layoutManager().layouts()],layers=len(pr.mapLayers()),invalid=[l.name() for l in pr.mapLayers().values() if not l.isValid()])
with open('results/tables/team_project.csv','w') as f:
 w=csv.writer(f);w.writerow(['layer','valid','crs','source'])
 for l in pr.mapLayers().values():w.writerow([l.name(),l.isValid(),l.crs().authid(),l.source().replace(str(Path.cwd()),'.')])
pr.clear();crs=QgsCoordinateReferenceSystem('EPSG:'+str(cfg['crs']));pr.setCrs(crs)
tr=QgsCoordinateTransform(QgsCoordinateReferenceSystem('EPSG:4326'),crs,pr)
def save(name,typ,fields,rows):
 l=QgsVectorLayer(typ+'?crs=EPSG:32643&'+'&'.join('field='+k for k in fields.split()),name,'memory')
 feats=[]
 for g,attrs in rows:
  f=QgsFeature(l.fields());f.setGeometry(g);f.setAttributes([str(a) for a in attrs]);feats.append(f)
 assert l.dataProvider().addFeatures(feats)[0]
 opt=QgsVectorFileWriter.SaveVectorOptions();opt.layerName=name
 if name!='wards':opt.actionOnExistingFile=QgsVectorFileWriter.CreateOrOverwriteLayer
 res=QgsVectorFileWriter.writeAsVectorFormatV3(l,db,pr.transformContext(),opt);assert res[0]==0,res
 report[name]=len(feats)
wards=[];groups=collections.defaultdict(list);bad=[]
src=QgsVectorLayer('data/raw/gba.geojson','ward','ogr')
for f in src.getFeatures():
 c,n=int(f['corporation_id']),int(f['ward_id']);uid=f'GBA25-{c:02}-{n:03}'
 g=f.geometry();g.transform(tr)
 if not g.isGeosValid():bad.append(uid);g=g.makeValid();g.convertGeometryCollectionToSubclass(Qgis.GeometryType.Polygon)
 g.convertToMultiType();assert g.isGeosValid() and g.area()>0
 groups[f['Corporation']].append(g);wards.append((g,[uid,c,n,f['Corporation'],f['ward_name']]))
assert len(set(a[0] for g,a in wards))==369
report['repairs']=bad;report['counts']={k:len(v) for k,v in groups.items()}
save('wards','MultiPolygon','ward_uid corp_id ward_no corporation ward_name',wards)
def union(gs):
 g=QgsGeometry.unaryUnion(gs);g.convertToMultiType();assert g.isGeosValid();return g
corps=[(union(gs),[k]) for k,gs in groups.items()]
save('corporations','MultiPolygon','corporation',corps)
city=union([g for g,a in corps]);report['area_km2']=city.area()/1e6;report['overlap_m2']=sum(g.area() for g,a in wards)-city.area()
save('city','MultiPolygon','name',[(city,['GBA'])])
buf=city.buffer(cfg['edge_buffer_m'],32);buf.convertToMultiType();save('buffer_2km','MultiPolygon','metres',[(buf,[cfg['edge_buffer_m']])])
legacy=QgsVectorLayer(str(next(Path('cache').rglob('wards_fixed.gpkg'))),'old','ogr')
old=union([f.geometry() for f in legacy.getFeatures()]);report['legacy_symmetric_difference_km2']=city.symDifference(old).area()/1e6
z=zipfile.ZipFile('data/raw/bmrcl.zip')
def rows(t):return list(csv.DictReader(io.TextIOWrapper(z.open(t+'.txt'))))
data={n[:-4]:rows(n[:-4]) for n in z.namelist() if n[:-4] in 'agency stops routes trips stop_times shapes calendar calendar_dates feed_info'.split()}
report['metro_tables']={k:[len(v),list(v[0])] for k,v in data.items()}
report['metro_feed']=data['feed_info'];st={r['stop_id']:r for r in data['stops']};routes={r['route_id'] for r in data['routes']};trips={r['trip_id']:r for r in data['trips']};lines=collections.defaultdict(set);seq={};shapes={r['shape_id'] for r in data['shapes']};cal={r['service_id'] for r in data['calendar']}
for t in trips.values():assert t['route_id'] in routes and t['shape_id'] in shapes and t['service_id'] in cal
for v in data['stop_times']:
 tid=v['trip_id'];s=st[v['stop_id']];assert int(v['stop_sequence'])>seq.get(tid,-1);seq[tid]=int(v['stop_sequence'])
 parent=s['parent_station'] or s['stop_id'];assert parent in st;lines[parent].add(trips[tid]['route_id'])
def pt(x,y):
 return QgsGeometry.fromPointXY(tr.transform(QgsPointXY(float(x),float(y))))
def point(s):return pt(s['stop_lon'],s['stop_lat'])
entr=[(point(s),[i,s['parent_station'],s['stop_name']]) for i,s in st.items() if s['location_type']=='2' and s['parent_station'] in lines]
has={a[1] for g,a in entr}
stations=[(point(st[i]),[i,st[i]['stop_name'],','.join(sorted(v)),int(len(v)>1),int(i not in has)]) for i,v in lines.items()]
save('stations','Point','station_id station_name lines interchange proxy_needed',stations)
save('entrances','Point','gate_id station_id gate_name',entr)
report['interchanges']=[a[1] for g,a in stations if a[3]];report['proxy']=[a[1] for g,a in stations if a[4]]
report['per_line']={k:sum(k in v for v in lines.values()) for k in routes}
bus=list(csv.DictReader(io.TextIOWrapper(zipfile.ZipFile('data/raw/bmtc.zip').open('stops.txt'))))
eng=QgsGeometry.createGeometryEngine(city.constGet());eng.prepareGeometry()
bst=[(point(v),[v['stop_id'],v['stop_name']]) for v in bus];report['bus_inside']=sum(eng.intersects(g.constGet()) for g,a in bst)
save('bus_stops','Point','stop_id stop_name',[(g,a) for g,a in bst if buf.intersects(g)])
json.dump(report,open('results/validation/spatial.json','w'),indent=2,ensure_ascii=False)
print({k:v for k,v in report.items() if k not in ('metro_tables','metro_feed','repairs','invalid')},len(bad))
