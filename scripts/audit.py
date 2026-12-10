from pathlib import Path
from osgeo import gdal,ogr
import csv,hashlib,json,zipfile,io,collections
import numpy as np
gdal.UseExceptions();ogr.UseExceptions()
R=Path('data/raw');C=Path('cache');M=Path('data/metadata');rows=[];assets=[];cfg=json.load(open('config/project.json'))
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
orig='https://github.com/77-Div-77/Transit_Gap/tree/2eead3f68ca22cb3f8c8be16e8cfe51e3fc88f3f'
def base(p):
 path=str(p);h=sha(p);assets.append([path,p.stat().st_size,h])
 pub,url,date,lic,status,note='TransitGap team',orig,'unknown','upstream rights unverified','team derivative','Legacy geography or local subset. Do not merge regional variants.'
 if 'planet' in path or 'Pedestrian' in path or 'OSM' in path:
  pub='OSM contributors via BBBike';date='2026-12-01 extract' if 'planet' in path else 'unknown';lic='ODbL 1.0 © OpenStreetMap contributors';note='Direct BBBike attachment or tracked team metadata. Provider https://extract.bbbike.org/. Check grade and permissions.'
 if p.suffix=='.tif':
  pub='Team via WorldPop';date='2025 inferred from QGIS reference';lic='WorldPop CC BY 4.0 inferred, verify lineage';note='https://hub.worldpop.org/geodata/summary?id=73807 . Resampling unknown, blocked for totals.'
 if p.name=='worldpop_window.tif':
  pub='WorldPop, University of Southampton';url=json.load(open(M/'worldpop.json'))['url'];date='2025 R2025A v1';lic='WorldPop CC BY 4.0 with ODbL exception, see DATA_SOURCES';status='publisher model, native subset';note='Constrained persons per cell. Native pixel copy, not a census.'
 if p.name=='walk_candidates.npz':
  pub='TransitGap via BBBike © OSM contributors';url=orig;date='2026-12-01';lic='ODbL 1.0';status='derived';note='Shared coordinates, see scripts/topology.py. Routing not validated.'
 if p.name=='gba.geojson':
  pub='Bengaluru Votes';url='https://github.com/snarayanank2/bengaluru-votes/blob/8fda40d06735977f6809b6f0fb2f6f030e640bd5/data/gba.geojson';date='2025 final, mirror 2026-11-13';lic='Repo MIT, underlying government rights unclear';status='secondary';note='Counts matched gazettes. Polygon fidelity not certified.'
 if p.name in ('bmtc.zip','bmrcl.zip'):
  bus=p.name=='bmtc.zip';pub='Vonter';repo='bmtc' if bus else 'bmrcl';rev=cfg['gtfs_commit'] if bus else 'b5c5a690bb2a3c9a7eb836119660cfee63e16e13';url=f'https://github.com/Vonter/{repo}-gtfs/blob/{rev}/gtfs/{repo}.zip';date='20261204–20271204' if bus else '20261205–20271205';lic='ODbL 1.0 credit Vonter and upstream providers';status='unofficial';note='Structural checks only. No frequency inference.'
 if p.name=='study.gpkg':
  pub='TransitGap';url='local derivation, see scripts/spatial.py and network.py';date=cfg['date'];lic='inherit per input, see DATA_SOURCES.md';status='derived';note='GBA, GTFS or BBBike per layer. Screening only.'
 return dict(path=path,sha256=h,publisher=pub,source=url,acquired=cfg['date'],reference=date,licence=lic,status=status,limitations=note,format=p.suffix[1:])
def scan(p):
 r=base(p)
 if p.suffix=='.npz':
  a=np.load(p);v=a['xy'];rows.append(dict(r,layer='walk_candidates',count=len(a['edges']),crs='32643',bbox=[*map(float,v.min(axis=0)),*map(float,v.max(axis=0))],schema='xy | edges(u,v,road_fid) | length_m',validation='positive lengths and index bounds'))
 elif p.suffix in ['.gpkg','.geojson']:
  d=ogr.Open(str(p))
  for l in d:
   s=l.GetSpatialRef();e=l.GetExtent() if l.GetFeatureCount() else None
   rows.append(dict(r,layer=l.GetName(),count=l.GetFeatureCount(),crs=s.GetAuthorityCode(None) if s else 'unknown',bbox=[e[0],e[2],e[1],e[3]] if e else '',schema='|'.join(k.GetName()+':'+k.GetTypeName() for k in l.schema),geometry=ogr.GeometryTypeToName(l.GetGeomType()),validation='OGR open, extent, schema, count'))
 elif p.suffix=='.tif':
  d=gdal.Open(str(p));a=d.ReadAsArray();g=d.GetGeoTransform();nd=d.GetRasterBand(1).GetNoDataValue();v=a[a!=nd];rows.append(dict(r,layer=p.stem,count=str(a.shape),crs=d.GetSpatialRef().GetAuthorityCode(None),bbox=[g[0],g[3]+a.shape[0]*g[5],g[0]+a.shape[1]*g[1],g[3]],schema=str(a.dtype),pixel=g[1],nodata=nd,valid=len(v),min=float(v.min()),max=float(v.max()),raw_sum=float(v.sum(dtype=float)),validation='read all cells, no unit conversion'))
 elif p.suffix=='.csv':
  with p.open(encoding='utf-8-sig') as f:
   it=csv.reader(f);h=next(it);rows.append(dict(r,layer=p.stem,schema=h,count=sum(1 for i in it),validation='parsed CSV'))
 elif p.name in ['bmtc.zip','bmrcl.zip']:
  z=zipfile.ZipFile(p);bus=p.name=='bmtc.zip';stats=json.load(open('results/validation/'+('gtfs' if bus else 'spatial')+'.json'))
  for t in 'agency stops routes trips stop_times shapes calendar calendar_dates feed_info'.split():
   if t+'.txt' not in z.namelist():continue
   n,h=(stats[t]['rows'],stats[t]['schema']) if bus else stats['metro_tables'][t];box=''
   if t in ['stops','shapes']:
    if bus and t=='stops':box=stats['stop_bbox']
    else:
     it=csv.reader(io.TextIOWrapper(z.open(t+'.txt')));hdr=next(it);i=next(i for i,k in enumerate(hdr) if k.endswith('_lon'));j=i-1
     lo=la=999;hi=ha=-999
     for rec in it:
      x,y=float(rec[i]),float(rec[j]);lo=min(lo,x);la=min(la,y);hi=max(hi,x);ha=max(ha,y)
     box=[lo,la,hi,ha]
   rows.append(dict(r,layer=t,count=n,schema=h,crs='4326' if box else '',bbox=box,validation='see results/validation',format='GTFS CSV in ZIP'))
 elif p.suffix in ('.zip','.qgz'):rows.append(dict(r,layer=p.stem,count=len(zipfile.ZipFile(p).namelist()),validation='archive inspected'))
for p in sorted([p for root in (R,C,Path('data/processed')) for p in root.rglob('*') if p.is_file() and not p.name.endswith(('-wal','-shm', '-journal')) and (root != Path('data/processed') or p.name in {'study.gpkg','walk_candidates.npz'})]):scan(p)
with open(M/'source_manifest.csv','w') as o:
 w=csv.DictWriter(o,list(dict.fromkeys(k for r in rows for k in r)));w.writeheader();w.writerows(rows)
with open(M/'files.csv','w') as o:
 w=csv.writer(o);w.writerow(['path','bytes','sha256']);w.writerows(assets)
print(len(rows),len(assets))
