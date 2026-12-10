"""Independent checks on the distributed rasters, layers, tables and project."""
import csv,json,os,sqlite3
from pathlib import Path
from osgeo import gdal
os.environ.setdefault("QT_QPA_PLATFORM","offscreen")
from qgis.core import QgsApplication,QgsProject

cfg=json.loads(Path("config/project.json").read_text())["stage4"]
w=cfg["weights"]
assert set(w)==set("WST") and min(w.values())>=0 and abs(sum(w.values())-1)<1e-12
eps=cfg["population_tolerance"]
db=sqlite3.connect("file:data/processed/Stage4.gpkg?mode=ro",uri=True)
db.execute("attach 'file:data/processed/TransitGap.gpkg?mode=ro' as old")
def val(q):
    return db.execute(q).fetchone()[0]
def rows(name):
    with open("results/tables/"+name+".csv") as f:
        return list(csv.DictReader(f))
assert val("pragma quick_check")=="ok"
assert val("select count(*) from gpkg_geometry_columns where srs_id=32643")==5
db.execute("create temp view d as select * from demand_accessibility_index")
n=val("select count(*) from d")
assert n==val("select count(distinct cell_id) from d")==val("select count(*) from old.stage3_demand_access")
assert val("select count(*) from d join old.stage3_demand_access s using(cell_id) where d.combined_status=s.combined_status and d.known_pop is s.known_pop")==n
for col in "WSTA":
    assert not val(f"select count(*) from d where {col} not between 0 and 1")
assert not val("select count(*) from d where (A is null)!=(W is null or S is null or T is null) or (metro_status=1 and T is not 1) or (combined_status=0 and T is not 0) or (bus_status=0 and metro_status=0 and W!=0)")
assert val(f"select max(abs(A-W*{w['W']}-S*{w['S']}-T*{w['T']})) from d")<1e-10
assert not val("select count(*) from d where known_pop<0 or is_nodata!=(known_pop is null) or combined_status=-1 and positive_demand=1")
assert val("select avg(A) from d where metro_status=1")>val("select avg(A) from d where combined_status=0")
assert not val("select count(*) from d left join underserved_demand g using(cell_id) where (g.cell_id is not null)!=coalesce(d.combined_status=0 and d.known_pop>0,0)")
assert not val("select count(*) from d where linked_status=1 and (board_stop is null or best_transfer_m is null or best_transfer_m>400 or board_walk_m>400)")
x,y,*_=json.loads(Path("data/metadata/worldpop.json").read_text())["srcWin"]
ds=gdal.Open("data/processed/worldpop_2025_native.tif")
a=ds.ReadAsArray()
nd=ds.GetRasterBand(1).GetNoDataValue()
native_total=0.
for key,p,f in db.execute("select cell_id,native_pop,in_city_fraction from d"):
    _,i,j=key.split("-")
    v=float(a[int(i)-y,int(j)-x])
    assert (p is None and v==nd) or v==p,(key,v,p)
    if p is not None:
        native_total+=v*f
assert val("select count(distinct cell_id) from demand_ward_allocation")==n
assert not val("""select count(*) from (select cell_id from demand_ward_allocation join d using(cell_id)
group by cell_id having abs(sum(cell_fraction)-in_city_fraction)>1e-7 or min(cell_fraction)<=0 or abs(sum(population)-known_pop)>0.00001)""")
city=rows("city_statistics")[0]
wards=rows("ward_statistics")
corps=rows("corporation_statistics")
assert len(wards)==369 and len(corps)==5
assert abs(native_total-float(city["population"]))<eps
for r in wards+corps+[city]:
    f=lambda k:float(r[k])
    assert abs(f("combined_pop")+f("combined_unknown_pop")+f("underserved_pop")-f("population"))<eps
    assert abs(f("direct_pop")+f("assisted_pop")-f("both_pop")-f("combined_pop"))<eps
    if r in wards:
        continue
    subset=[s for s in wards if "area" in r or s["corporation"]==r["corporation"]]
    for k in ["population"]+[k for k in city if k.endswith("_pop")]:
        assert abs(sum(float(s[k]) for s in subset)-f(k))<eps
    assert abs(sum(float(s["scored_pop"])*float(s["weighted_A"]) for s in subset)-f("weighted_A")*f("scored_pop"))<eps
for rank,k in [("rank_absolute","underserved_pop"),("rank_percentage","underserved_pct")]:
    assert [float(r[k]) for r in sorted(wards,key=lambda r:int(r[rank]))]==sorted([float(r[k]) for r in wards],reverse=True)
assert abs(sum(float(r["population"]) for r in rows("underserved_clusters"))-float(city["underserved_pop"]))<eps
stations=rows("metro_station_statistics")
assert len({r["station_id"] for r in stations})==88
assert all(r["screen"]=="Insufficient data" for r in stations if int(r["proxy_only"]))
app=QgsApplication([],False)
app.initQgis()
p=QgsProject.instance()
assert p.read(str(Path("qgis/TransitGap_Stage4.qgz").resolve()))
bad=[l.name() for l in p.mapLayers().values() if not l.isValid()]
assert not bad,bad
layouts=len(p.layoutManager().layouts())
assert layouts>=17 and p.crs().authid()=="EPSG:32643"
for ext in ["png","pdf"]:
    maps=list(Path("maps/stage4").glob("*."+ext))+list(Path("results/figures").glob("0[789]*."+ext))
    assert len(maps)==9 and min(m.stat().st_size for m in maps)>5000
result=dict(passed=True,cells=n,allocation_rows=val("select count(*) from demand_ward_allocation"),boundary_cells=val("select count(*) from d where ward_count>1"),nodata=val("select sum(is_nodata) from d"),native_clipped_population=native_total,absolute_error=abs(native_total-float(city["population"])),tolerance=eps,wards=len(wards),corporations=len(corps),stations=len(stations),gap_points=val("select count(*) from underserved_demand"),valid_layers=len(p.mapLayers()),layouts=layouts)
print(result)
Path("results/validation/stage4_checks.json").write_text(json.dumps(result,indent=2)+"\n")
