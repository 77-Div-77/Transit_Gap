"""Build the Stage 4 demand, ward, corporation and station layers from Stage 3."""
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path
import sqlite3

import numpy as np
from osgeo import gdal, ogr, osr
from scipy.ndimage import label
from scipy.spatial import cKDTree

gdal.UseExceptions()
ogr.UseExceptions()
cfg = json.loads(Path("config/project.json").read_text())
settings = cfg["stage4"]
weights = settings["weights"]
folder = Path(cfg["out"])
source_path = folder / "TransitGap.gpkg"
tables = Path("results/tables")
target_path = folder / "Stage4.gpkg"
tol = settings["population_tolerance"]


def export(name, records):
    dest = tables / (name + ".csv")
    part = dest.with_suffix(".tmp")
    with part.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(records[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)
    part.replace(dest)


def records(name):
    with (tables / (name + ".csv")).open() as stream:
        yield from csv.DictReader(stream)


def score(row):
    bus, metro, linked = (row[k + "_status"] for k in ("bus", "metro", "linked"))
    walking = service = transfer = None
    if bus >= 0 and metro >= 0:
        bus_score = 1 - row["bus_network_m"] / cfg["bus_m"] if bus == 1 else 0.
        metro_score = 1 - row["metro_network_m"] / cfg["metro_m"] if metro == 1 else 0.
        walking = max(0., bus_score, metro_score)
        service = min(1., (row["route_count"] + metro) / settings["route_cap"])
    if metro == 1:
        transfer = 1.
    elif metro == 0 and linked == 1:
        transfer = max(0., 1 - row["best_transfer_m"] / cfg["transfer_m"])
    elif metro == 0 and linked == 0:
        transfer = 0.
    components = dict(W=walking, S=service, T=transfer)
    index = None
    if None not in components.values():
        index = sum(weights[key] * value for key, value in components.items())
    return dict(**components, A=index, low_score=None if index is None else int(index < settings["low_score"]))


def add_population(count, record, pop):
    count["shares"] += 1
    if pop is None:
        count["nodata_shares"] += 1
        return
    assert pop >= 0
    count["population"] += pop
    for name, column in (("bus","bus_status"), ("direct","metro_status"),
                         ("assisted","linked_status"), ("combined","combined_status")):
        status = record[column]
        if status == 1:
            count[name + "_pop"] += pop
        elif status < 0:
            count[name + "_unknown_pop"] += pop
    if record["metro_status"] == record["linked_status"] == 1:
        count["both_pop"] += pop
    if record["combined_status"] == 0:
        count["underserved_pop"] += pop
        if record["snap_m"] is None:
            count["gap_unsnapped_pop"] += pop
    if record["A"] is not None:
        count["scored_pop"] += pop
        count["weighted"] += pop * record["A"]
        if record["low_score"]:
            count["low_pop"] += pop


def summarize(meta, count, stops, routes, linked):
    names = ("population bus_pop direct_pop assisted_pop both_pop combined_pop underserved_pop "
             "combined_unknown_pop bus_unknown_pop direct_unknown_pop assisted_unknown_pop "
             "scored_pop low_pop gap_unsnapped_pop nodata_shares shares").split()
    row = dict(meta)
    row.update({key: count[key] for key in names})
    row["index_excluded_pop"] = count["population"] - count["scored_pop"]
    for mode in ("bus", "direct", "assisted", "combined", "underserved", "combined_unknown", "scored"):
        row[mode + "_pct"] = 100 * count[mode + "_pop"] / count["population"] if count["population"] else None
    row["weighted_A"] = count["weighted"] / count["scored_pop"] if count["scored_pop"] else None
    row["low_pct_of_scored"] = 100 * count["low_pop"] / count["scored_pop"] if count["scored_pop"] else None
    row.update(stop_count=len(stops), route_count=len(routes), linked_route_count=len(linked))
    return row


def add_layer(output, name, geometry_type, rows, geometries, srs):
    layer = output.CreateLayer(name, srs, geometry_type, options=["SPATIAL_INDEX=YES"])
    fields = list(rows[0])
    for field in fields:
        sample = next((row[field] for row in rows if row[field] is not None), None)
        kind = ogr.OFTString if isinstance(sample, str) else ogr.OFTReal
        if field in {"shares","nodata_shares","route_count","stop_count","linked_route_count",
                     "ward_count","cluster_id","low_score","positive_demand","snap_ok",
                     "rank_absolute","rank_percentage","flags","in_buffer","proxy_only",
                     "mapped_entrances","nearby_stops","connected_stops","unresolved_stops",
                     "continuous_routes","is_nodata","bus_status","metro_status","linked_status","combined_status"}:
            kind = ogr.OFTInteger
        layer.CreateField(ogr.FieldDefn(field, kind))
    layer.StartTransaction()
    for row, geom in zip(rows, geometries, strict=True):
        feature = ogr.Feature(layer.GetLayerDefn())
        feature.SetGeometry(geom)
        for key, value in row.items():
            if value is not None:
                feature.SetField(key, value)
        layer.CreateFeature(feature)
    layer.CommitTransaction()
    assert layer.GetFeatureCount() == len(rows)


def point(row):
    geom = ogr.Geometry(ogr.wkbPoint)
    geom.AddPoint_2D(row["demand_x"], row["demand_y"])
    return geom


def clusters(demand, allocations, ward_info):
    cells = []
    for row in demand:
        row["cluster_id"] = None
        if row["positive_demand"]:
            _, r, c = row["cell_id"].split("-")
            cells.append((int(r), int(c), row))
    rr, cc = np.asarray([(r,c) for r,c,_ in cells]).T
    rr -= rr.min()
    cc -= cc.min()
    grid = np.zeros((rr.max()+1,cc.max()+1), dtype=bool)
    grid[rr,cc] = True
    regions, n = label(grid)
    ids = regions[rr,cc]
    mass = np.bincount(ids, weights=[row["known_pop"] for _,_,row in cells])
    ranking = sorted(range(1,n+1), key=lambda i: (-mass[i],i))
    rank = {key:i for i,key in enumerate(ranking,1)}
    wards = defaultdict(Counter)
    xy = defaultdict(lambda: np.zeros(2))
    number = Counter()
    for region, (_,_,row) in zip(ids,cells):
        k = rank[region]
        row["cluster_id"] = k
        number[k] += 1
        xy[k] += np.array([row["demand_x"],row["demand_y"]])*row["known_pop"]
        for uid, fraction, pop in allocations[row["cell_id"]]:
            wards[k][uid] += pop
    results = []
    for k, key in enumerate(ranking,1):
        uid = wards[k].most_common(1)[0][0]
        x,y = xy[k]/mass[key]
        results.append(dict(cluster_id=k, population=float(mass[key]), cells=number[k],
                            ward_count=len(wards[k]), leading_ward=ward_info[uid]["ward_name"],
                            corporation=ward_info[uid]["corporation"], easting=x, northing=y,
                            above_screen=int(mass[key]>=settings["cluster_min_population"])))
    return results


def station_screen(source, demand):
    station_features = list(source.GetLayerByName("stage3_stations"))
    route_values = [f["continuous_routes"] for f in station_features if f["continuous_routes"]>0]
    cutoff = float(np.quantile(route_values, settings["weak_route_quantile"]))
    xy = np.array([(r["demand_x"], r["demand_y"]) for r in demand])
    tree = cKDTree(xy)
    stations = []
    for f in station_features:
        row = dict(f.items())
        p = f.GetGeometryRef().GetPoint_2D()
        selected = tree.query_ball_point(p, settings["station_context_m"])
        for status, category in ((0,"gap"),(-1,"unknown"),(1,"covered")):
            row["nearby_"+category+"_pop"] = sum(demand[i]["known_pop"] or 0. for i in selected
                                                    if demand[i]["combined_status"]==status)
        row["context_cells"] = len(selected)
        reasons = []
        if row["proxy_only"] or (row["continuous_routes"] == 0 and row["unresolved_stops"]):
            category = "Insufficient data"
        elif not row["continuous_routes"]:
            category = "Weak"
            reasons.append("No supported route")
        else:
            if row["connected_stops"] <= settings["weak_stop_max"]:
                reasons.append("Few transfer stops")
            if row["continuous_routes"] <= cutoff:
                reasons.append("Low route count")
            if row["nearest_confirmed_m"] > settings["long_transfer_m"]:
                reasons.append("Long walk")
            category = ["Stronger","Watch","Weak"][min(len(reasons),2)]
        row.update(screen=category, flags=len(reasons), reasons=" / ".join(reasons),
                   route_q25=cutoff, context_radius_m=settings["station_context_m"])
        stations.append(row)
    stations.sort(key=lambda r: (["Weak","Watch","Stronger","Insufficient data"].index(r["screen"]),
                                 -r["flags"],-r["nearby_gap_pop"],r["station_id"]))
    return stations


def run():
    assert set(weights)=={"W","S","T"} and min(weights.values())>=0 and abs(sum(weights.values())-1)<1e-12
    source = ogr.Open(str(source_path))
    srs = osr.SpatialReference()
    srs.ImportFromEPSG(cfg["crs"])
    db = sqlite3.connect(f"file:{source_path}?mode=ro",uri=True)
    db.row_factory = sqlite3.Row
    ward_info = {f["ward_uid"]:dict(f.items()) for f in source.GetLayerByName("wards")}
    allocations = defaultdict(list)
    for key, uid, fraction, pop in db.execute("SELECT cell_id,ward_uid,cell_fraction,population FROM population_ward_allocation"):
        allocations[key].append((uid,fraction,pop))
    services = {r["cell_id"]:r for r in records("stage4_cell_services")}
    demand = []
    city = Counter()
    totals = defaultdict(Counter)
    for r in db.execute("""SELECT a.cell_id,a.known_pop,a.snap_m,a.bus_network_m,a.metro_network_m,
            a.linked_network_m,a.bus_status,a.metro_status,a.linked_status,a.combined_status,
            p.population AS native_pop,p.in_city_fraction,p.demand_x,p.demand_y,p.is_nodata
            FROM stage3_demand_access a JOIN population_demand_cells p USING(cell_id) ORDER BY p.fid"""):
        row = dict(r)
        key = row["cell_id"]
        shares = allocations[key]
        principal = min(shares,key=lambda s:(-s[1],s[0]))[0]
        detail = services.pop(key)
        row.update(ward_uid=principal, ward_name=ward_info[principal]["ward_name"],
                   corporation=ward_info[principal]["corporation"],ward_count=len(shares),
                   route_count=int(detail["route_count"]),board_stop=detail["board_stop"] or None,
                   best_transfer_m=float(detail["best_transfer_m"]) if detail["best_transfer_m"] else None,
                   board_walk_m=float(detail["board_walk_m"]) if detail["board_walk_m"] else None,
                   snap_ok=int(row["snap_m"] is not None),
                   positive_demand=int(row["combined_status"]==0 and (row["known_pop"] or 0)>0))
        row.update(score(row))
        row["confidence"] = ("NoData" if row["is_nodata"] else "Unresolved baseline" if row["combined_status"]<0
                             else "Unmatched origin" if not row["snap_ok"] else "Partial modes" if row["A"] is None
                             else "Modelled")
        row["access_path"] = ("Direct and assisted" if row["metro_status"]==row["linked_status"]==1
                              else "Direct" if row["metro_status"]==1 else "Assisted" if row["linked_status"]==1
                              else "Unresolved" if row["combined_status"]<0 else "Underserved")
        add_population(city,row,row["known_pop"])
        for uid, fraction, pop in shares:
            add_population(totals[uid],row,pop)
        demand.append(row)
    assert not services and len(demand)==len(allocations)
    cluster_rows = clusters(demand, allocations, ward_info)
    station_rows = station_screen(source, demand)
    # A point on a shared boundary belongs to the lexicographically first touching ward.
    stop_layer = source.GetLayerByName("stage3_stop_connectivity")
    stop_ward = {}
    for ward in source.GetLayerByName("wards"):
        uid = ward["ward_uid"]
        stop_layer.SetSpatialFilter(ward.GetGeometryRef())
        for stop in stop_layer:
            sid = stop["stop_id"]
            stop_ward[sid] = min(uid,stop_ward.get(sid,uid))
    stop_layer.SetSpatialFilter(None)
    stop_sets, route_sets, link_sets = (defaultdict(set) for _ in range(3))
    for sid, uid in stop_ward.items():
        stop_sets[uid].add(sid)
    for row in records("stage4_stop_routes"):
        uid = stop_ward.get(row["stop_id"])
        if uid:
            route_sets[uid].add(row["route_id"])
            if row["metro_connected"]=="1":
                link_sets[uid].add(row["route_id"])
    wards = [summarize(info,totals[k],stop_sets[k],route_sets[k],link_sets[k])
             for k,info in sorted(ward_info.items())]
    for key, field in (("underserved_pop","rank_absolute"),("underserved_pct","rank_percentage")):
        for i,row in enumerate(sorted(wards,key=lambda r:(-r[key],r["ward_uid"])),1):
            row[field]=i
    corps = []
    for name in sorted({r["corporation"] for r in wards}):
        ids = [k for k,r in ward_info.items() if r["corporation"]==name]
        total = Counter()
        for uid in ids:
            total.update(totals[uid])
        sets = [set().union(*(group[k] for k in ids)) for group in (stop_sets,route_sets,link_sets)]
        corps.append(summarize(dict(corporation=name,ward_count=len(ids)),total,*sets))
    city_row = summarize(dict(area="GBA",ward_count=len(wards)),city,
                         *[set().union(*group.values()) for group in (stop_sets,route_sets,link_sets)])
    for level in (wards,corps):
        for key in ("population","bus_pop","direct_pop","assisted_pop","combined_pop","underserved_pop",
                    "combined_unknown_pop","scored_pop","low_pop"):
            assert abs(sum(r[key] for r in level)-city_row[key])<tol, key
    for name, rows in (("ward_statistics",wards),("corporation_statistics",corps),
                       ("city_statistics",[city_row]),("metro_station_statistics",station_rows),
                       ("underserved_clusters",cluster_rows)):
        export(name,rows)
    gap = [r for r in demand if r["positive_demand"]]
    export("underserved_demand",gap)
    out = target_path.with_suffix(".building.gpkg")
    out.unlink(missing_ok=True)
    db_out = ogr.GetDriverByName("GPKG").CreateDataSource(str(out))
    cells = source.GetLayerByName("population_demand_cells")
    def cell_geometries():
        for row, feature in zip(demand,cells,strict=True):
            assert row["cell_id"]==feature["cell_id"]
            yield feature.GetGeometryRef().Clone()
    add_layer(db_out,"demand_accessibility_index",cells.GetGeomType(),demand,cell_geometries(),srs)
    add_layer(db_out,"underserved_demand",ogr.wkbPoint,gap,(point(row) for row in gap),srs)
    for name, original, key, rows in (("ward_accessibility_statistics","wards","ward_uid",wards),
                                     ("corporation_accessibility_statistics","corporations","corporation",corps),
                                     ("weak_metro_connectivity","stage3_stations","station_id",station_rows)):
        layer = source.GetLayerByName(original)
        geometries = {f[key]:f.GetGeometryRef().Clone() for f in layer}
        add_layer(db_out,name,layer.GetGeomType(),rows,(geometries[r[key]] for r in rows),srs)
    db_out.CopyLayer(source.GetLayerByName("population_ward_allocation"),"demand_ward_allocation")
    db_out = None
    with sqlite3.connect(out) as conn:
        for table, key in (("demand_accessibility_index","cell_id"),("underserved_demand","cell_id"),
                           ("ward_accessibility_statistics","ward_uid"),("weak_metro_connectivity","station_id"),
                           ("corporation_accessibility_statistics","corporation"),("demand_ward_allocation","cell_id,ward_uid")):
            conn.execute(f"CREATE UNIQUE INDEX key_{table} ON {table}({key})")
        assert conn.execute("pragma quick_check").fetchone()[0]=="ok"
    out.replace(target_path)
    print(city_row)
    print(len(gap),"Stage 5 demand points",len(cluster_rows),"contiguous groups")
    print(Counter(row["screen"] for row in station_rows))


if __name__ == "__main__":
    run()
