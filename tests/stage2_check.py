"""Validate the delivered files from any extracted project root."""
import json
import os
from pathlib import Path
import sqlite3
import zipfile

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
import numpy as np
from osgeo import gdal, ogr
ogr.UseExceptions()
from qgis.core import QgsApplication, QgsProject
from scipy.spatial import cKDTree

db = Path("data/processed/TransitGap.gpkg")
build = json.loads(Path("results/validation/stage2_build.json").read_text())
with sqlite3.connect(f"file:{db}?mode=ro", uri=True) as conn:
    assert conn.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
    def no_rows(sql):
        assert conn.execute(sql).fetchone() is None, sql
    assert conn.execute("SELECT count(*) FROM wards").fetchone()[0] == 369
    for child, key, parent, pk in [
        ("bmtc_route_stop","stop_id","bmtc_stops","stop_id"),
        ("bmtc_route_stop","pattern_id","bmtc_routes","pattern_id"),
        ("bmtc_trips","pattern_id","bmtc_routes","pattern_id"),
        ("bmtc_routes","route_id","bmtc_routes_catalog","route_id"),
        ("metro_entrances","station_id","metro_stations","station_id"),
        ("population_ward_allocation","ward_uid","wards","ward_uid"),
        ("population_ward_allocation","cell_id","population_demand_cells","cell_id")]:
        no_rows(f"SELECT {key} FROM {child} EXCEPT SELECT {pk} FROM {parent}")
    no_rows("SELECT pattern_id FROM bmtc_route_stop GROUP BY pattern_id HAVING count(*)<>max(stop_order) OR count(*)<>count(DISTINCT stop_order)")
    no_rows("SELECT cell_id FROM population_ward_allocation GROUP BY cell_id HAVING sum(cell_fraction)>1.000000001 OR min(cell_fraction)<0")
    no_rows("SELECT cell_id FROM population_demand_cells WHERE population<0 OR (population IS NULL)<>is_nodata")
    no_rows("""SELECT a.cell_id FROM population_ward_allocation a JOIN population_demand_cells d USING(cell_id)
               GROUP BY a.cell_id HAVING abs(sum(a.cell_fraction)-max(d.in_city_fraction))>1e-9
               OR abs(sum(a.population)-max(d.allocated_population))>1e-7""")
    no_rows("SELECT cell_id FROM population_demand_cells EXCEPT SELECT cell_id FROM population_ward_allocation")
    a = conn.execute("SELECT sum(population) FROM population_ward_allocation").fetchone()[0]
    b = conn.execute("SELECT sum(allocated_population) FROM population_demand_cells").fetchone()[0]
    assert abs(a-b) < .001
    assert abs(b-build["population"]["independent_city_clip"]) < .1
    assert not conn.execute("SELECT table_name FROM gpkg_geometry_columns WHERE srs_id<>32643").fetchall()
    for table, col in conn.execute("SELECT table_name,column_name FROM gpkg_geometry_columns"):
        assert conn.execute("SELECT 1 FROM sqlite_master WHERE name=?", (f"rtree_{table}_{col}",)).fetchone()

dataset = ogr.Open(str(db))
checks={}
for layer in dataset:
    if layer.GetGeomType()==ogr.wkbNone:
        continue
    assert abs(layer.GetSpatialRef().GetLinearUnits()-1)<1e-12
    invalid=empty=0
    for feat in layer:
        geom=feat.GetGeometryRef()
        if not geom or geom.IsEmpty():
            empty+=1
        elif not geom.IsValid():
            invalid+=1
    assert invalid == 0, layer.GetName()
    assert empty == (len(build["bus"]["missing_shapes"]) if layer.GetName()=="bmtc_routes" else 0)
    checks[layer.GetName()] = layer.GetFeatureCount()
for graph in ("pedestrian","road"):
    data=np.load(f"data/processed/{graph}_graph.npz")
    edges=data["edges"]
    assert np.min(edges)>=0 and np.max(edges)<len(data["xy"])
    assert np.all(np.bincount(edges.ravel(),minlength=len(data["xy"]))>0)
    assert np.all(data["length_m"]>0)
    assert np.array_equal(data["component"][edges[:,0]],data["component"][edges[:,1]])
    assert np.allclose(data["length_m"],np.linalg.norm(data["xy"][edges[:,0]]-data["xy"][edges[:,1]],axis=1))
    assert len(edges)==build[graph]["edges"]

tree=cKDTree(np.load("data/processed/pedestrian_graph.npz")["xy"])
align={}
for key in ("bmtc_stops","metro_stations","metro_entrances"):
    layer=dataset.GetLayerByName(key)
    if key=="bmtc_stops":
        layer.SetAttributeFilter("in_buffer = 1")
    d,_=tree.query([f.GetGeometryRef().GetPoint_2D() for f in layer])
    align[key]={"median_m":float(np.median(d)), "p95_m":float(np.percentile(d,95)),
                "over_100m":int((d>100).sum()), "max_m":float(d.max())}
metro_shapes={f["line_id"]:f.GetGeometryRef().Clone() for f in dataset.GetLayerByName("metro_lines")}
metro_residuals=[]
for f in dataset.GetLayerByName("metro_stations"):
    for key in f["lines"].split(","):
        metro_residuals.append((f.GetGeometryRef().Distance(metro_shapes[key]),f["station_name"],key))
align["metro_line_residual_top10"]=sorted(metro_residuals,reverse=True)[:10]
native=gdal.Open("data/raw/worldpop_window.tif")
out=gdal.Open("data/processed/worldpop_2025_native.tif")
assert native.GetGeoTransform()==out.GetGeoTransform() and native.GetProjection()==out.GetProjection()
assert native.GetRasterBand(1).GetNoDataValue()==out.GetRasterBand(1).GetNoDataValue()
assert np.array_equal(native.ReadAsArray(),out.ReadAsArray())

app=QgsApplication([],False)
app.initQgis()
project=QgsProject.instance()
qgz=Path("qgis/TransitGap_Bengaluru.qgz")
assert project.read(str(qgz.resolve())) and project.crs().authid()=="EPSG:32643"
assert all(l.isValid() for l in project.mapLayers().values())
has_access = bool(project.mapLayersByName("Combined access to metro"))
assert len(project.layoutManager().layouts()) == (11 if has_access else 5)
for layout in project.layoutManager().layouts():
    from qgis.core import QgsLayoutItemMap
    maps = [item for item in layout.items() if isinstance(item, QgsLayoutItemMap)]
    assert len(maps) == 1 and len(maps[0].layers()) >= 2
assert len(project.layerTreeRoot().children())==10
with zipfile.ZipFile(qgz) as z:
    xml=z.read(next(n for n in z.namelist() if n.endswith(".qgs")))
    assert b"/workspace/" not in xml and b"../data/processed/TransitGap.gpkg" in xml
for suffix in ("pdf","png"):
    assert all(list(Path("maps").glob(f"{i:02d}_*.{suffix}")) for i in range(1, 6))
summary=dict(spatial_feature_counts=checks, allocated_people=b, allocation_sql_delta=a-b, alignment=align,
             qgis_layers=len(project.mapLayers()), layouts=5)
Path("results/validation/stage2_checks.json").write_text(json.dumps(summary,indent=2))
print("PASS GeoPackage checks, route relationships, population conservation, graph arrays and QGIS portability")
