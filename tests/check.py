import json,sqlite3,hashlib,csv,zipfile,os
from pathlib import Path
import numpy as np
from osgeo import ogr,gdal
ogr.UseExceptions();gdal.UseExceptions()
def read(k):return json.load(open('results/validation/'+k+'.json'))
s=read('spatial');assert s['counts']==dict(West=112,Central=63,East=50,North=72,South=72)
p=Path('data/processed/study.gpkg')
with sqlite3.connect('file:'+str(p)+'?mode=ro',uri=True) as c:
 assert c.execute('pragma integrity_check').fetchone()[0]=='ok'
 assert c.execute('select count(distinct ward_uid) from wards').fetchone()[0]==369
 assert not c.execute('select station_id from entrances except select station_id from stations').fetchall()
 assert not c.execute("select station_id from stations where proxy_needed='0' except select station_id from entrances").fetchall()
 assert c.execute('select count(*) from stations').fetchone()[0]==88
 assert c.execute("select count(*) from metro_lines where name like 'Pink%'").fetchone()[0]==2
d=ogr.Open(str(p))
for l in d:
 assert l.GetSpatialRef().GetAuthorityCode(None)=='32643' and l.GetFeatureCount()>0
 if l.GetName() in ['wards','city','corporations','buffer_2km']:
  for f in l:assert f.GetGeometryRef().IsValid()
assert s['overlap_m2']<1
print('PASS geometry, keys, layers, station linkage and database integrity')
t=read('gtfs');assert t['within_feed'] and t['active_trips'] and not sum(t['errors'].values())
a=np.load('data/processed/walk_candidates.npz');assert a['edges'][:,:2].max()<len(a['xy']) and (a['length_m']>0).all()
assert read('population')['wards_with_cells']==369
print('PASS bus relationships, candidate graph and raster support')
for row in csv.DictReader(open('data/metadata/files.csv')):
 f=Path(row['path'])
 if not f.exists() and (f.as_posix().startswith(('cache/','data/raw/timetables/')) or f.name in {'Transit_Gap_GitHub.zip','planet_77.126,12.636_78.149,13.340.gpkg'}):continue
 assert hashlib.file_digest(f.open('rb'),'sha256').hexdigest()==row['sha256'],f
print('PASS SHA-256 checks')
from qgis.core import QgsApplication,QgsProject
os.environ['QT_QPA_PLATFORM']='offscreen'
app=QgsApplication([],False);app.initQgis();proj=QgsProject.instance()
assert proj.read(str(Path('qgis/TransitGap_Stage1.qgz').resolve()))
assert len(proj.mapLayers())==12 and all(l.isValid() for l in proj.mapLayers().values())
print('PASS portable QGIS project, 12 layers')
