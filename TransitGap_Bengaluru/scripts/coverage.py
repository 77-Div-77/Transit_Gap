from osgeo import ogr,osr,gdal
import csv,json,collections,zipfile,io
from pathlib import Path
ogr.UseExceptions();gdal.UseExceptions()
d=ogr.Open('data/processed/study.gpkg');city=d.GetLayerByName('city').GetNextFeature();g=city.GetGeometryRef();s=g.GetSpatialReference();box=g.GetEnvelope()
def pct(b):
 x,X,y,Y=b
 return round(100*max(0,min(X,box[1])-max(x,box[0]))*max(0,min(Y,box[3])-max(y,box[2]))/((box[1]-box[0])*(box[3]-box[2])),3)
with open('results/tables/extent_screen.csv','w') as o:
 w=csv.writer(o);w.writerow(['file','layer','city_bbox_overlap_pct','interpretation'])
 for p in Path('cache').rglob('*'):
  if p.suffix=='.gpkg':
   src=ogr.Open(str(p))
   for l in src:
    if not l.GetFeatureCount() or not l.GetSpatialRef():continue
    cr=l.GetSpatialRef();cr.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER);tr=osr.CoordinateTransformation(cr,s);x,X,y,Y=l.GetExtent();a,b,c,e=tr.TransformBounds(x,y,X,Y,21)
    v=pct((a,c,b,e));w.writerow([p,l.GetName(),v,'extent only' if v>=99.99 else 'partial bbox'])
  elif p.suffix=='.tif':
   r=gdal.Open(str(p));x,u,_,y,_,v=r.GetGeoTransform();w.writerow([p,'band 1',pct((x,x+r.RasterXSize*u,y+r.RasterYSize*v,y)),'regional clip'])
z=zipfile.ZipFile('data/raw/bmtc.zip');ids={r['stop_id'] for r in csv.DictReader(io.TextIOWrapper(z.open('stops.txt')))};rid={r['route_id'] for r in csv.DictReader(io.TextIOWrapper(z.open('routes.txt')))}
with open('results/tables/bus_versions.csv','w') as o:
 w=csv.writer(o);w.writerow(['layer','features','unique_ids','ids_in_new_feed','list_length_mismatches','directions'])
 for p in Path('cache').rglob('BMTC*.gpkg'):
  src=ogr.Open(str(p));l=src.GetLayer(0);route='Routes' in p.name;key='stop' if route else 'route';seen=set();bad=0;di=collections.Counter()
  for f in l:
   seen.add(f['id']);val=f[key+'_list'];bad+=len(json.loads(val) if isinstance(val,str) else val)!=f[key+'_count']
   if route:di[f['direction_id']]+=1
  w.writerow([p.stem,l.GetFeatureCount(),len(seen),len(seen&(rid if route else ids)),bad,dict(di)])
