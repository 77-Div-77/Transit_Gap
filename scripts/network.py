from osgeo import ogr,gdal,osr
import numpy as np,json,collections,csv
from pathlib import Path
gdal.UseExceptions();ogr.UseExceptions()
supplied=next(Path('data/raw').glob('planet*.gpkg'),None)
p=supplied if supplied is not None else next(Path('cache').glob('planet*/*.gpkg'));db='data/processed/study.gpkg';d=ogr.Open(db)
f=d.GetLayerByName('buffer_2km').GetNextFeature();b=f.GetGeometryRef().Clone();srs=b.GetSpatialReference()
geo=osr.SpatialReference();geo.ImportFromEPSG(4326);geo.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
bb=b.Clone();bb.TransformTo(geo);x,X,y,Y=bb.GetEnvelope();assert 77.126<x<X<78.149 and 12.636<y<Y<13.340
report={'buffer_bbox':[x,y,X,Y]}
d=None
for table,layer,where in [('multilinestrings','metro_lines',"""other_tags LIKE '%"route"=>"subway"%' AND other_tags LIKE '%Namma Metro%'"""),('points','osm_gates',"""other_tags LIKE '%"railway"=>"subway_entrance"%'"""),('points','controls',"highway IN ('crossing','traffic_signals','stop','give_way') OR barrier IS NOT NULL"),('lines','roads',"highway IS NOT NULL")]:
 gdal.VectorTranslate(db,str(p),options=gdal.VectorTranslateOptions(format='GPKG',accessMode='overwrite',layers=[table],layerName=layer,where=where,spatFilter=(x,y,X,Y),dstSRS='EPSG:32643',preserveFID=False))
d=ogr.Open(db)
for t in ['metro_lines','osm_gates','controls','roads']:report[t]=d.GetLayerByName(t).GetFeatureCount()
l=d.GetLayerByName('roads');h=collections.Counter();coords=[];tags=collections.Counter()
for f in l:
 h[f['highway']]+=1;v=f.GetGeometryRef().GetPoints();coords.extend(v)
 for k in ['foot','access','bridge','tunnel','oneway','layer','sidewalk','motor_vehicle']:
  if '"'+k+'"=>' in (f['other_tags'] or ''):tags[k]+=1
a=np.array(coords)[:,:2];del coords
u,n=np.unique(a,axis=0,return_counts=True);report.update(highways=h,tags=tags,shared_vertices=int(sum(n>1)))
with open('results/tables/junction_candidates.csv','w') as o:
 w=csv.writer(o);w.writerow(['easting','northing','occurrences'])
 for xy,c in zip(u[n>1],n[n>1]):w.writerow([*xy,c])
json.dump(report,open('results/validation/network.json','w'),indent=2);print(str(report)[:340])
