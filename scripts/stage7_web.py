"""Build a single-file Leaflet demonstration from the authoritative GeoPackages."""
from pathlib import Path
import json,csv,io,base64,re
from osgeo import ogr,osr
from PIL import Image,ImageDraw
ogr.UseExceptions()
p=Path('data/processed')
db=[ogr.Open(str(p/(n+'.gpkg'))) for n in ['TransitGap','Stage4','Stage5','Stage6']]
def srs(n):
    s=osr.SpatialReference()
    s.ImportFromEPSG(n)
    s.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
    return s
geo=osr.CoordinateTransformation(srs(32643),srs(4326))
merc=osr.CoordinateTransformation(srs(32643),srs(3857))
back=osr.CoordinateTransformation(srs(3857),srs(4326))
obj={}
def layer(name,i,table,keys='',tol=0):
    vals=[]
    for f in db[i].GetLayerByName(table):
        g=f.geometry().Clone()
        if tol:g=g.SimplifyPreserveTopology(tol)
        g.Transform(geo)
        vals.append(dict(type='Feature',properties={k:f[k] for k in keys.split()},geometry=json.loads(g.ExportToJson(['COORDINATE_PRECISION=6']))))
    obj[name]=dict(type='FeatureCollection',features=vals)
layer('wards',1,'ward_accessibility_statistics','ward_uid ward_name corporation corp_id population combined_pct underserved_pop underserved_pct weighted_A combined_unknown_pop',15)
layer('corp',0,'corporations','corporation',15)
layer('rail',0,'metro_lines','line_name',10)
layer('stations',1,'weak_metro_connectivity','station_name screen connected_stops continuous_routes nearest_confirmed_m unresolved_stops proxy_only')
layer('pilot',2,'pilot_area','ward',2)
layer('candidates',2,'feeder_candidate_stops','candidate kind individual road')
layer('cells',3,'scenario_demand','cell_id population baseline heuristic optimized')
for k in ['heuristic','optimized']:
    layer(k+'Line',2,k+'_feeder_routes','route station length_m transfer_m attachment',2)
    layer(k+'Stops',2,k+'_feeder_stops','candidate station route length_m individual exclusive status reason')
obj['stops']=[[round(y,6),round(x,6),f['stop_name']] for f in db[0].GetLayerByName('stage3_stop_connectivity') for x,y,_ in [geo.TransformPoint(*f.geometry().GetPoint_2D())]]
with open('results/stage6/scenario_comparison.csv') as f:obj['stats']=list(csv.DictReader(f))
# Display corridor footprints once, rather than shipping overlapping pattern vertices.
def parts(g):
    if g.GetPointCount():yield g.GetPoints()
    else:
        for child in g:yield from parts(child)
def raster(name,source,bounds,size,filtering):
    x,y,x1,y1=bounds
    a,b,_=merc.TransformPoint(x,y)
    c,d,_=merc.TransformPoint(x1,y1)
    a,c=min(a,c)-1500,max(a,c)+1500
    b,d=min(b,d)-1500,max(b,d)+1500
    im=Image.new('P',(size,size),0)
    im.putpalette([255,255,255,55,111,146,172,192,199]+[0]*759)
    draw=ImageDraw.Draw(im)
    ly=db[0].GetLayerByName(source)
    ly.SetSpatialFilterRect(x,y,x1,y1)
    ly.SetAttributeFilter(filtering)
    count=0
    for f in ly:
        if not f.geometry():continue
        g=f.geometry().Simplify(10 if name=='bus' else 2)
        g.Transform(merc)
        count+=1
        for line in parts(g):draw.line([((u-a)*size/(c-a),(d-v)*size/(d-b)) for u,v,*_ in line],1 if name=='bus' else 2,width=2)
    buf=io.BytesIO()
    im.save(buf,'PNG',transparency=0,optimize=True)
    obj[name]=dict(url='data:image/png;base64,'+base64.b64encode(buf.getvalue()).decode(),bounds=[back.TransformPoint(u,v)[:2][::-1] for u,v in [(a,b),(c,d)]],features=count)
def bbox(layer,pad):
    x,x1,y,y1=layer.GetExtent()
    return x-pad,y-pad,x1+pad,y1+pad
raster('bus','bmtc_routes',bbox(db[0].GetLayerByName('study_area'),2500),3200,'local_pattern=1')
raster('roads','road_network',bbox(db[2].GetLayerByName('pilot_area'),1500),2000,"highway IN ('residential','primary','secondary','tertiary','trunk','unclassified')")
leaf=Path('/usr/share/javascript/leaflet')
html=Path('scripts/demo_template.html').read_text()
css=re.sub(r'url\([^)]+\)','none',(leaf/'leaflet.css').read_text())
js=(leaf/'leaflet.min.js').read_text().split('//# sourceMappingURL')[0]
license=Path('/usr/share/doc/libjs-leaflet/copyright').read_text()
html=html.replace('__CSS__',css).replace('__LEAF__',js).replace('__DATA__',json.dumps(obj,ensure_ascii=False,separators=(',',':')).replace('</','<\\/'))
Path('demo').mkdir(exist_ok=True)
Path('demo/TransitGap.html').write_text(html+'\n<!-- Leaflet license\n'+license.replace('--','—')+'\n-->')
print(len(html),len(obj['stops']),obj['bus']['features'])
