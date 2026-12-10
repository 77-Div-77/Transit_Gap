from osgeo import gdal,ogr
import numpy as np,sys,json,hashlib,subprocess
from pathlib import Path
gdal.UseExceptions()
url='https://data.worldpop.org/GIS/Population/Global_2015_2030/R2025A/2025/IND/v1/100m/constrained/ind_pop_2025_CN_100m_R2025A_v1.tif'
p=Path('data/raw/worldpop_window.tif');meta=Path('data/metadata/worldpop.json')
if not p.exists():
 src=Path(sys.argv[1]) if len(sys.argv)>1 else Path('india.tif')
 if not src.exists():subprocess.run(['curl','-fLsS',url,'-o',str(src)],check=True)
 d=gdal.Open(str(src));assert d.GetSpatialRef().GetAuthorityCode(None)=='4326' and abs(d.GetGeoTransform()[1]-1/1200)<1e-10
 x,y,X,Y=json.load(open('results/validation/network.json'))['buffer_bbox']
 inv=gdal.InvGeoTransform(d.GetGeoTransform());i,j=map(int,gdal.ApplyGeoTransform(inv,x,Y));I,J=map(int,gdal.ApplyGeoTransform(inv,X,y));window=[i-1,j-1,I-i+3,J-j+3]
 v=d.ReadAsArray(*window);gdal.Translate(str(p),d,srcWin=window,creationOptions=['COMPRESS=DEFLATE'])
 assert np.array_equal(v,gdal.Open(str(p)).ReadAsArray(),equal_nan=True)
 json.dump(dict(url=url,bytes=src.stat().st_size,national_sha256=hashlib.file_digest(src.open('rb'),'sha256').hexdigest(),source_dimensions=[d.RasterXSize,d.RasterYSize],srcWin=window,exact_window=True),meta.open('w'),indent=2)
d=gdal.Open(str(p));a=d.ReadAsArray();nd=d.GetRasterBand(1).GetNoDataValue();v=a[a!=nd];assert v.min()>=0
g=d.GetGeoTransform();m=gdal.GetDriverByName('MEM').Create('',d.RasterXSize,d.RasterYSize,1,gdal.GDT_UInt16);m.SetProjection(d.GetProjection());m.SetGeoTransform(g)
ds=ogr.Open('data/processed/study.gpkg');l=ds.ExecuteSQL('SELECT fid+0 AS burn_id, geom FROM wards',dialect='SQLITE');gdal.RasterizeLayer(m,[1],l,options=['ATTRIBUTE=burn_id']);ds.ReleaseResultSet(l);ids=m.ReadAsArray();sel=ids>0
r=dict(shape=a.shape,transform=g,nodata=nd,centres=int(sel.sum()),unknown=int((sel&(a==nd)).sum()),wards_with_cells=len(np.unique(ids[sel])),known_cell_sum=float(a[sel&(a!=nd)].sum(dtype=float)))
print(r);json.dump(r,open('results/validation/population.json','w'),indent=2)
