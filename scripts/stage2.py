"""Build the Stage 2 GeoPackage from the immutable Stage 1 inputs."""
import collections
import csv
import hashlib
import io
import json
import os
import re
import sqlite3
import zipfile
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
import numpy as np
from osgeo import gdal, ogr, osr
from qgis.core import (QgsApplication, QgsFeature, QgsGeometry, QgsPointXY,
                       QgsRectangle, QgsSpatialIndex)
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

gdal.UseExceptions()
ogr.UseExceptions()
app = QgsApplication([], False)
app.initQgis()
config = json.loads(Path("config/project.json").read_text())
root = Path(config["out"])
raw = Path(config["raw"])
source = ogr.Open(str(root / "study.gpkg"))
assert config["crs"] == 32643
path = root / "TransitGap.build.gpkg"
if path.exists():
    path.unlink()
db = ogr.GetDriverByName("GPKG").CreateDataSource(str(path))
crs = osr.SpatialReference()
crs.ImportFromEPSG(config["crs"])
wgs = osr.SpatialReference()
wgs.ImportFromEPSG(4326)
wgs.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
project = osr.CoordinateTransformation(wgs, crs)
stats = {}

def layer(name, kind, fields):
    result = db.CreateLayer(name, crs if kind != ogr.wkbNone else None, kind)
    for key, typ in fields:
        result.CreateField(ogr.FieldDefn(key, typ))
    return result

def insert(target, geom, values):
    feature = ogr.Feature(target.GetLayerDefn())
    if geom is not None:
        feature.SetGeometry(geom)
    for i, value in enumerate(values):
        if value is not None:
            feature.SetField(i, value)
    target.CreateFeature(feature)

def table(name, fields, rows):
    target = layer(name, ogr.wkbNone, fields)
    target.StartTransaction()
    for values in rows:
        insert(target, None, values)
    target.CommitTransaction()

def copy(old, new):
    return db.CopyLayer(source.GetLayerByName(old), new, options=["SPATIAL_INDEX=YES"])

S, I, F = ogr.OFTString, ogr.OFTInteger, ogr.OFTReal
def strings(names):
    return [(name, S) for name in names.split()]

def qgeom(geom):
    result = QgsGeometry()
    assert result.fromWkb(bytes(geom.ExportToWkb())) is not False
    return result

def ogeom(geom):
    return ogr.CreateGeometryFromWkb(bytes(geom.asWkb()))

def xy(lon, lat):
    return project.TransformPoint(float(lon), float(lat))[:2]

def point(x, y):
    geom = ogr.Geometry(ogr.wkbPoint)
    geom.AddPoint_2D(x, y)
    return geom

def line(points):
    geom = ogr.Geometry(ogr.wkbLineString)
    for x, y in points:
        geom.AddPoint_2D(x, y)
    return geom

def rows(archive, name):
    with archive.open(name + ".txt") as binary:
        yield from csv.DictReader(io.TextIOWrapper(binary, encoding="utf-8-sig"))

def load_shapes(feed):
    shapes = collections.defaultdict(list)
    for row in rows(feed, "shapes"):
        shapes[row["shape_id"]].append((row["shape_pt_lon"], row["shape_pt_lat"]))
    return shapes

city_layer = copy("city", "study_area")
city_feature = city_layer.GetNextFeature()
city = qgeom(city_feature.GetGeometryRef())
copy("buffer_2km", "analysis_buffer")
ward_layer = copy("wards", "wards")
copy("corporations", "corporations")
index = QgsSpatialIndex()
wards = {}
multipart = 0
for f in ward_layer:
    g = qgeom(f.GetGeometryRef())
    assert g.isGeosValid() and g.area() > 0
    record = QgsFeature(f.GetFID())
    record.setGeometry(g)
    index.addFeature(record)
    wards[f.GetFID()] = (f["ward_uid"], g)
    multipart += len(g.asMultiPolygon()) > 1
assert len({uid for uid, _ in wards.values()}) == 369
engines = {}
for fid, (_, geom) in wards.items():
    engine = QgsGeometry.createGeometryEngine(geom.constGet())
    engine.prepareGeometry()
    engines[fid] = engine
holes = sorted((QgsGeometry.fromPolygonXY([ring]).area()
                for poly in city.asMultiPolygon() for ring in poly[1:]), reverse=True)
overlaps = []
for fid, (uid, geom) in wards.items():
    for other in index.intersects(geom.boundingBox()):
        if other > fid and engines[other].intersects(geom.constGet()):
            area = geom.intersection(wards[other][1]).area()
            if area > 0.01:
                overlaps.append([uid, wards[other][0], area])
stats["wards"] = dict(count=len(wards), multipart=multipart, holes=len(holes),
                      hole_m2=sum(holes), largest_holes_m2=holes[:10],
                      overlaps_over_001m2=overlaps)
with zipfile.ZipFile(raw / "bmtc.zip") as bus:
    stops = {r["stop_id"]: r for r in rows(bus, "stops")}
    local = {f["stop_id"] for f in source.GetLayerByName("bus_stops")}
    stop_layer = layer("bmtc_stops", ogr.wkbPoint,
                       strings("stop_id stop_name stop_code") + [("in_buffer", I), ("in_city", I)])
    city_engine = QgsGeometry.createGeometryEngine(city.constGet())
    city_engine.prepareGeometry()
    stop_layer.StartTransaction()
    coincidences = collections.Counter()
    for key, r in stops.items():
        x, y = xy(r["stop_lon"], r["stop_lat"])
        coincidences[(r["stop_lat"], r["stop_lon"])] += 1
        p = QgsGeometry.fromPointXY(QgsPointXY(x, y))
        insert(stop_layer, point(x, y), [key, r["stop_name"], r["stop_code"],
               int(key in local), int(key in local and city_engine.intersects(p.constGet()))])
    stop_layer.CommitTransaction()
    routes = {r["route_id"]: r for r in rows(bus, "routes")}
    trips = {r["trip_id"]: r for r in rows(bus, "trips")}
    sequences = collections.defaultdict(list)
    for r in rows(bus, "stop_times"):
        sequences[r["trip_id"]].append((int(r["stop_sequence"]), r["stop_id"]))
    patterns = {}
    trip_keys = {}
    for tid, r in trips.items():
        key = (r["route_id"], r["direction_id"], r["shape_id"], tuple(s for _, s in sequences[tid]))
        pid = "P-" + hashlib.sha256(json.dumps(key, ensure_ascii=False).encode()).hexdigest()[:24]
        patterns[pid] = key
        trip_keys[tid] = pid
    shapes = load_shapes(bus)
    route_layer = layer("bmtc_routes", ogr.wkbLineString,
                         strings("pattern_id route_id route_name direction_id shape_id geom_status") + [("local_pattern", I)])
    route_layer.StartTransaction()
    projected = {}
    missing = []
    for pid, (rid, direction, sid, seq) in patterns.items():
        if sid not in projected:
            coords = [xy(*p) for p in shapes.get(sid, [])]
            coords = [p for i, p in enumerate(coords) if not i or coords[i-1] != p]
            g = line(coords) if len(coords) >= 2 else None
            projected[sid] = g if g is not None and g.IsValid() and g.Length() > 0 else None
        geom = projected[sid]
        if geom is None:
            missing.append([pid, rid, sid])
        insert(route_layer, geom, [pid, rid, routes[rid]["route_short_name"],
               direction, sid, "gtfs_shape" if geom else "unavailable", int(any(i in local for i in seq))])
    route_layer.CommitTransaction()
    table("bmtc_route_stop", strings("pattern_id") + [("stop_order", I), ("stop_id", S)],
          ([pid, i, sid] for pid, p in patterns.items() for i, sid in enumerate(p[3], 1)))
    table("bmtc_trips", strings("trip_id pattern_id service_id"),
          ([tid, trip_keys[tid], r["service_id"]] for tid, r in trips.items()))
    table("bmtc_routes_catalog", strings("route_id short_name long_name"),
          ([rid, r["route_short_name"], r["route_long_name"]] for rid, r in routes.items()))
    stats["bus"] = dict(stops=len(stops), local=len(local), patterns=len(patterns), routes=len(routes),
                         trips=len(trips), coincident_coordinate_groups=sum(v>1 for v in coincidences.values()),
                         nameless=sum(not r["stop_name"].strip() for r in stops.values()),
                         missing_shapes=missing)

copy("stations", "metro_stations")
copy("entrances", "metro_entrances")
with zipfile.ZipFile(raw / "bmrcl.zip") as metro:
    shapes = load_shapes(metro)
    metro_trips = list(rows(metro, "trips"))
    target = layer("metro_lines", ogr.wkbLineString,
                   strings("line_id line_name shape_id source"))
    for route in rows(metro, "routes"):
        rid = route["route_id"]
        ids = sorted({r["shape_id"] for r in metro_trips if r["route_id"] == rid})
        shape_id, geom = max(((sid, line([xy(*p) for p in shapes[sid]])) for sid in ids),
                             key=lambda item: item[1].Length())
        assert geom.IsValid() and geom.Length() > 0
        insert(target, geom, [rid, route["route_short_name"], shape_id, "Vonter GTFS / OSM"])
print("Boundaries and transit complete", flush=True)

raster_path = raw / "worldpop_window.tif"
processed_raster = root / "worldpop_2025_native.tif"
raster = gdal.Open(str(raster_path))
values = raster.ReadAsArray()
gdal.Translate(str(processed_raster), raster, creationOptions=["COMPRESS=DEFLATE"])
assert np.array_equal(values, gdal.Open(str(processed_raster)).ReadAsArray())
nodata = raster.GetRasterBand(1).GetNoDataValue()
assert np.all(np.isfinite(values)) and np.min(values[values != nodata]) >= 0
x0, dx, _, y0, _, dy = raster.GetGeoTransform()
offset_x, offset_y = json.loads(Path("data/metadata/worldpop.json").read_text())["srcWin"][:2]
vertices = np.array([xy(x0 + col*dx, y0 + row*dy)
                     for row in range(values.shape[0]+1) for col in range(values.shape[1]+1)])
vertices = vertices.reshape(values.shape[0]+1, values.shape[1]+1, 2)
target = layer("population_demand_cells", ogr.wkbPolygon,
               strings("cell_id") + [("population", F), ("in_city_fraction", F), ("allocated_population", F),
                                     ("demand_x", F), ("demand_y", F), ("is_nodata", I)])
alloc = layer("population_ward_allocation", ogr.wkbNone,
              strings("cell_id ward_uid") + [("cell_fraction", F), ("population", F)])
target.StartTransaction()
cell_count = missing_count = cross_ward = 0
known_population = city_population = independent_total = 0.
fraction_correction = 0.
city_engine = QgsGeometry.createGeometryEngine(city.constGet())
city_engine.prepareGeometry()
for (row, col), value in np.ndenumerate(values):
    tl, tr = vertices[row,col], vertices[row,col+1]
    bl, br = vertices[row+1,col], vertices[row+1,col+1]
    cell = QgsGeometry.fromPolygonXY([[QgsPointXY(*p) for p in (tl,tr,br,bl,tl)]])
    if not city_engine.intersects(cell.constGet()):
        continue
    area = cell.area()
    parts = []
    used = None
    for fid in sorted(index.intersects(cell.boundingBox()), key=lambda fid: wards[fid][0]):
        engine = engines[fid]
        if not engine.intersects(cell.constGet()):
            continue
        whole = engine.contains(cell.constGet())
        piece = cell if whole else wards[fid][1].intersection(cell)
        if piece.isEmpty() or piece.area() <= 0:
            continue
        if used is not None:
            original = piece.area()
            piece = piece.difference(used)
            fraction_correction += max(0, original - piece.area())
        if piece.area() > 0:
            parts.append((wards[fid][0], piece.area()/area))
            used = piece if used is None else used.combine(piece)
        if whole:
            break
    if not parts:
        continue
    fraction = min(1., sum(f for _, f in parts))
    scale = fraction / sum(f for _, f in parts)
    pop = None if value == nodata else float(value)
    key = f"IND25-{offset_y+row}-{offset_x+col}"
    loc = used.pointOnSurface().asPoint()
    insert(target, ogeom(cell), [key, pop, fraction, None if pop is None else pop*fraction,
                                  loc.x(), loc.y(), int(pop is None)])
    for ward_uid, f in parts:
        insert(alloc, None, [key, ward_uid, f*scale, None if pop is None else pop*f*scale])
    cell_count += 1
    cross_ward += len(parts) > 1
    missing_count += pop is None
    if pop is not None:
        known_population += pop
        city_population += pop*fraction
        intersection_area = area if city_engine.contains(cell.constGet()) else city.intersection(cell).area()
        independent_total += pop * min(1., intersection_area / area)
target.CommitTransaction()
stats["population"] = dict(cells=cell_count, nodata_cells=missing_count, shared_ward_cells=cross_ward,
                           sum_unallocated=known_population, allocated=city_population,
                           independent_city_clip=independent_total, subtracted_overlap_m2=fraction_correction)
print("Population allocation complete", flush=True)

roads = source.GetLayerByName("roads")
controls = source.GetLayerByName("controls")
copy("controls", "network_controls")
barriers = {}
for feature in controls:
    if feature["barrier"]:
        geom = feature.GetGeometryRef()
        if geom:
            barriers[geom.GetPoint_2D()] = feature["barrier"]

def tags(feature):
    return dict(re.findall(r'"([^"]+)"=>"([^"]*)"', feature["other_tags"] or ""))

def grade(attributes):
    explicit = attributes.get("layer", "0")
    if explicit == "0":
        if attributes.get("bridge", "no") != "no":
            return "bridge"
        if attributes.get("tunnel", "no") != "no":
            return "tunnel"
    return explicit

walk = collections.defaultdict(list)
drive = collections.defaultdict(list)
motor_highways = set("""motorway motorway_link trunk trunk_link primary primary_link secondary secondary_link
 tertiary tertiary_link unclassified residential living_street service road busway bus_guideway""".split())
prohibited = {"no", "private", "customers", "permit"}
ped_no = motor_highways.intersection({"motorway", "motorway_link", "trunk", "trunk_link", "busway", "bus_guideway"})
ped_no |= {"construction", "proposed", "raceway", "abandoned", "services", "rest_area", "disused", "platform"}
foot_yes = {"yes", "designated", "permissive"}
stats["roads_input"] = roads.GetFeatureCount()
for feature in roads:
    a = tags(feature)
    kind = feature["highway"]
    coords = feature.GetGeometryRef().GetPoints()
    level = grade(a)
    foot = a.get("foot")
    motor = next((a[k] for k in ("bus","psv","motor_vehicle","vehicle","access") if k in a), "")
    if kind not in ped_no and foot not in prohibited | {"use_sidepath"} and (a.get("access") not in prohibited or foot in foot_yes):
        direction = a.get("oneway:foot", "no")
        walk[level].append((feature.GetFID(), feature["osm_id"], kind, coords, direction, a))
    if kind in motor_highways and motor not in prohibited:
        direction = next((a[k] for k in ("oneway:bus","oneway:psv","oneway:motor_vehicle","oneway") if k in a),
                         "yes" if a.get("junction") in {"roundabout","circular"} or kind == "motorway" else "no")
        drive[level].append((feature.GetFID(), feature["osm_id"], kind, coords, direction, a))

def graph(groups, motor):
    prefix = "road" if motor else "pedestrian"
    nodes = {}
    segments = []
    attributes = []
    for level, ways in groups.items():
        for fid, osm, kind, coords, direction, rules in ways:
            for i, (p, q) in enumerate(zip(coords, coords[1:])):
                if p == q:
                    continue
                # Split unverified barriers by way, allowing travel up to the barrier from either side.
                # A barrier encountered within one way is split by side as well.
                def node(coord, position, side):
                    barrier = barriers.get(coord)
                    passable = {"cattle_grid", "toll_booth"} if motor else {"bollard","cattle_grid","cycle_barrier","stile","kissing_gate"}
                    marker = (fid, position, side) if barrier and barrier not in passable else ()
                    key = (*coord, level, marker)
                    return nodes.setdefault(key, len(nodes))
                start = node(p, i, "out")
                end = node(q, i+1, "in")
                segments.append((start, end))
                attributes.append((osm, kind, fid, direction, rules))
    edges = np.asarray(segments, dtype=np.int32)
    coords = np.asarray([(k[0], k[1]) for k in nodes], dtype=float)
    lengths = np.linalg.norm(coords[edges[:,0]]-coords[edges[:,1]], axis=1)
    assert np.all(np.isfinite(lengths)) and np.min(lengths)>0
    n, labels = connected_components(coo_matrix((np.ones(len(edges),dtype=bool), edges.T),
                                               shape=(len(coords),len(coords))).tocsr(), directed=False)
    direction_code = np.array([1 if a[3] in ("yes","1","true") else -1 if a[3]=="-1" else 0 for a in attributes], dtype=np.int8)
    np.savez_compressed(root / (prefix+"_graph.npz"), xy=coords, edges=edges, length_m=lengths,
                        component=labels, direction=direction_code)
    point_layer = layer(prefix+"_nodes", ogr.wkbPoint, [("node_id", I),("component", I),("degree",I)] + strings("level barrier"))
    degree = np.bincount(edges.ravel(), minlength=len(coords))
    point_layer.StartTransaction()
    for i, (x,y,level,_) in enumerate(nodes):
        insert(point_layer, point(x,y), [i,int(labels[i]),int(degree[i]),level,barriers.get((x,y))])
    point_layer.CommitTransaction()
    edge_layer = layer("road_network" if motor else "pedestrian_edges", ogr.wkbLineString,
                       [("edge_id",I),("u",I),("v",I),("length_m",F),("direction",I),("source_fid",I)] +
                       strings("osm_id highway access foot motor_vehicle bus turn_rules"))
    edge_layer.StartTransaction()
    for i, ((u,v), dist, (osm, kind, fid, _, rules)) in enumerate(zip(edges,lengths,attributes)):
        insert(edge_layer, line([coords[u],coords[v]]), [i,int(u),int(v),float(dist),int(direction_code[i]),fid,osm,kind,
               *(rules.get(k) for k in ("access","foot","motor_vehicle","bus")), "unverified"])
    edge_layer.CommitTransaction()
    sizes = np.bincount(labels)
    stats[prefix] = dict(nodes=len(coords), edges=len(edges), components=int(n), largest=int(max(sizes)),
                         isolated=int((degree==0).sum()), one_way=int(np.count_nonzero(direction_code)),
                         ways=sum(map(len,groups.values())))

graph(walk, False)
print("Pedestrian graph complete", flush=True)
graph(drive, True)
print("Road graph complete", flush=True)
table("dataset_metadata", strings("topic source scope"), [
    ["wards", "2025 final GBA geometry via Bengaluru Votes", "369 wards; polygon fidelity unverified"],
    ["bus", "Vonter BMTC GTFS 20261204", "Full feed; calendar is not frequency evidence"],
    ["metro", "Vonter BMRCL GTFS 20261205 / OpenStreetMap", "Four corridors; seven station-point proxies"],
    ["networks", "© OpenStreetMap contributors via BBBike", "2026-12-01; ODbL; preliminary routing"],
    ["population", "WorldPop 2025 India constrained R2025A v1", "Native values and projected area fractions"]])
del city_layer, ward_layer, source, target, stop_layer, route_layer, alloc, roads, controls
db = None
with sqlite3.connect(path) as conn:
    for t,k in [("wards","ward_uid"),("bmtc_stops","stop_id"),("bmtc_routes","pattern_id"),
                ("bmtc_trips","trip_id"),("bmtc_routes_catalog","route_id"),("metro_stations","station_id"),
                ("metro_entrances","gate_id"),("metro_lines","line_id"),("pedestrian_nodes","node_id"),
                ("pedestrian_edges","edge_id"),("road_nodes","node_id"),("road_network","edge_id"),
                ("population_demand_cells","cell_id"),("corporations","corporation")]:
        conn.execute(f"CREATE UNIQUE INDEX unique_{t} ON {t}({k})")
    for t, columns in [("bmtc_route_stop","pattern_id,stop_order"),("bmtc_route_stop","stop_id"),
                       ("bmtc_trips","pattern_id"),("population_ward_allocation","cell_id,ward_uid"),
                       ("population_ward_allocation","ward_uid"),("metro_entrances","station_id")]:
        conn.execute(f"CREATE INDEX idx_{t}_{columns.split(',')[0]} ON {t}({columns})")
path.replace(root / "TransitGap.gpkg")
Path("results/validation/stage2_build.json").write_text(json.dumps(stats, indent=2))
