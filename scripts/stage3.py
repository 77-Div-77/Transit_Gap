"""Citywide straight-line, network and route-continuous bus-to-metro access."""
from collections import Counter, defaultdict
from csv import DictReader, DictWriter
import datetime
from io import TextIOWrapper
import json
from pathlib import Path
import sqlite3
import sys
from zipfile import ZipFile

import numpy as np
from osgeo import ogr
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.network import Network

ogr.UseExceptions()
cfg = json.loads(Path("config/project.json").read_text())
processed = Path(cfg["out"])
db_path = processed / "TransitGap.gpkg"
tables = Path("results/tables")
validation = Path("results/validation")
bt, mt, tt = (cfg[k] for k in ("bus_m", "metro_m", "transfer_m"))
nearby_limit = cfg["routing_search_m"]
date = datetime.date.fromisoformat(cfg["date"])


def feed_rows(archive, table):
    with archive.open(table + ".txt") as f:
        yield from DictReader(TextIOWrapper(f, encoding="utf-8-sig"))


def active_services(archive):
    day = date.strftime("%Y%m%d")
    weekday = date.strftime("%A").lower()
    active = {r["service_id"] for r in feed_rows(archive, "calendar")
              if r["start_date"] <= day <= r["end_date"] and r[weekday] == "1"}
    if "calendar_dates.txt" in archive.namelist():
        for row in feed_rows(archive, "calendar_dates"):
            if row["date"] == day:
                (active.add if row["exception_type"] == "1" else active.discard)(row["service_id"])
    return active


def xy_for(layer):
    return np.asarray([f.GetGeometryRef().GetPoint_2D() for f in layer])


def nearest(origins, destinations):
    if not len(destinations):
        return np.full(len(origins), np.inf)
    return cKDTree(destinations).query(origins, workers=4)[0]


def write_csv(name, rows):
    if not rows:
        raise ValueError(f"Empty output {name}")
    with (tables / (name + ".csv")).open("w") as target:
        writer = DictWriter(target, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def finite(value):
    return round(float(value), 4) if np.isfinite(value) else None


def classify(straight, routed, threshold, origins_matched, uncertain_straight):
    """1 below limit, 0 outside, -1 unresolved within the geometric bound."""
    yes = routed <= threshold + 1e-8
    unresolved = ((straight <= threshold + 1e-8) & (~origins_matched | ~np.isfinite(routed))
                  | (uncertain_straight <= threshold + 1e-8))
    return np.where(yes, 1, np.where(unresolved, -1, 0))


def route_projection(line, stops, tolerance, max_offset):
    """Project ordered visits to the shape, preferring the closest forward match."""
    start = line[:-1]
    delta = np.diff(line, axis=0)
    length = np.linalg.norm(delta, axis=1)
    keep = length > 0
    start, delta, length = start[keep], delta[keep], length[keep]
    chain = np.r_[0, np.cumsum(length)[:-1]]
    progress, offset, chain_break = [], [], []
    previous = -np.inf
    for point in stops:
        diff = point - start
        part = np.clip(np.einsum("ij,ij->i", diff, delta) / length**2, 0, 1)
        positions = chain + part * length
        remaining = diff - part[:, None] * delta
        deviation = np.linalg.norm(remaining, axis=1)
        forward = (positions >= previous-tolerance) & (deviation <= max_offset)
        if np.any(forward):
            picked = np.argmin(np.where(forward, deviation, np.inf))
            chain_break.append(False)
        else:
            picked = np.argmin(deviation)
            chain_break.append(True)
        pos = positions[picked]
        progress.append(pos)
        offset.append(float(deviation[picked]))
        previous = max(previous, pos) if forward[picked] else pos
    return progress, offset, chain_break


def build():
    source = ogr.Open(str(db_path))
    with ZipFile(Path(cfg["raw"]) / "bmtc.zip") as feed:
        bus_services = active_services(feed)
        sample_stop_times = next(feed_rows(feed, "stop_times"))
        assert not {"pickup_type", "drop_off_type"} & set(sample_stop_times), (
            "Feed has explicit pickup or drop-off rules. Evaluate them per trip.")
    with ZipFile(Path(cfg["raw"]) / "bmrcl.zip") as feed:
        metro_services = active_services(feed)
        trips = {r["trip_id"] for r in feed_rows(feed, "trips") if r["service_id"] in metro_services}
        parent = {r["stop_id"]: r["parent_station"] or r["stop_id"] for r in feed_rows(feed, "stops")}
        active_stations = {parent[r["stop_id"]] for r in feed_rows(feed, "stop_times")
                           if r["trip_id"] in trips}
    with sqlite3.connect(db_path) as db:
        active_patterns = {pid for pid, sid in db.execute("SELECT DISTINCT pattern_id,service_id FROM bmtc_trips")
                           if sid in bus_services}
        sequences = defaultdict(list)
        for pid, sid in db.execute("SELECT pattern_id,stop_id FROM bmtc_route_stop ORDER BY pattern_id,stop_order"):
            if pid in active_patterns:
                sequences[pid].append(sid)
    serviced = {sid for seq in sequences.values() for sid in seq}
    all_bus = {}
    bus_xy, bus_ids, bus_names, bus_buffer = [], [], [], []
    stations = {}
    for f in source.GetLayerByName("metro_stations"):
        if f["station_id"] in active_stations:
            stations[f["station_id"]] = (f["station_name"], f["lines"], f.GetGeometryRef().GetPoint_2D())
    assert stations, "Check the Metro parent station ID mapping"
    gates, proxy = defaultdict(list), {}
    for f in source.GetLayerByName("metro_entrances"):
        if f["station_id"] in stations:
            gates[f["station_id"]].append((f["gate_id"], f.GetGeometryRef().GetPoint_2D()))
    for station in stations:
        proxy[station] = not gates[station]
    gate_ids = [gate for items in gates.values() for gate, _ in items]
    gate_xy = np.asarray([xy for items in gates.values() for _, xy in items])
    gate_lookup = {gate: i for i, gate in enumerate(gate_ids)}
    transfer_reference_xy = np.vstack((gate_xy, np.asarray([stations[s][2] for s in stations
                                             if proxy[s]]).reshape(-1, 2)))
    reference_tree = cKDTree(transfer_reference_xy)
    for f in source.GetLayerByName("bmtc_stops"):
        sid = f["stop_id"]
        p = f.GetGeometryRef().GetPoint_2D()
        all_bus[sid] = p
        if sid in serviced and (f["in_buffer"] or reference_tree.query(p)[0] <= tt):
            bus_ids.append(sid)
            bus_names.append(f["stop_name"])
            bus_xy.append(p)
            bus_buffer.append(f["in_buffer"])
    bus_xy = np.asarray(bus_xy)
    bus_lookup = {sid: i for i, sid in enumerate(bus_ids)}
    cell_ids, demand_xy, population, area, known = [], [], [], [], []
    for f in source.GetLayerByName("population_demand_cells"):
        cell_ids.append(f["cell_id"])
        demand_xy.append((f["demand_x"], f["demand_y"]))
        population.append(f["allocated_population"] or 0.0)
        area.append(f.GetGeometryRef().GetArea() * f["in_city_fraction"])
        known.append(not f["is_nodata"])
    demand_xy = np.asarray(demand_xy)
    population, area, known = map(np.asarray, (population, area, known))
    walk = Network(processed / "pedestrian_graph.npz")
    bs = walk.snap(bus_xy, cfg["walking_snap_m"]["bus"])
    gs = walk.snap(gate_xy, cfg["walking_snap_m"]["gate"])
    ds = walk.snap(demand_xy, cfg["walking_snap_m"]["demand"])
    print(f"Snapped {len(demand_xy):,} demand points, {len(bus_xy):,} stops and {len(gate_xy)} gates", flush=True)

    transfer_tree = cKDTree(bus_xy)
    transfer_rows, station_rows = [], []
    confirmed, possible = defaultdict(list), set()
    for station, (name, lines, p) in stations.items():
        references = gates[station] or [(None, p)]
        origins = sorted({i for _, point in references for i in transfer_tree.query_ball_point(point, tt)})
        connected, uncertain = [], []
        for gate, point in references:
            if not origins:
                continue
            gl = None if gate is None else gate_lookup[gate]
            euc = np.linalg.norm(bus_xy[origins] - point, axis=1)
            selector = np.asarray(origins)[euc <= tt + 1e-8]
            if not len(selector):
                continue
            distance = (np.full(len(selector), np.inf) if gl is None else
                        walk.distances_to(bs.select(selector), gs.select([gl]), nearby_limit, local=True))
            for i, walked in zip(selector, distance):
                status = ("station_point_proxy" if gl is None else
                          "unsupported_snap" if gs.edge[gl] < 0 or bs.edge[i] < 0 else
                          "connected" if walked <= tt+1e-8 else
                          "over_limit" if np.isfinite(walked) else "no_path_within_search")
                sid = bus_ids[i]
                transfer_rows.append(dict(station_id=station, station_name=name, gate_id=gate, stop_id=sid,
                    stop_name=bus_names[i], euclidean_m=finite(np.linalg.norm(bus_xy[i]-point)),
                    walk_m=finite(walked), status=status))
                if status == "connected":
                    connected.append(sid)
                    confirmed[sid].append((float(walked), station, gate))
                elif status != "over_limit":
                    possible.add(sid)
                    uncertain.append(sid)
        station_rows.append(dict(station_id=station, station_name=name, lines=lines,
            mapped_entrances=len(gates[station]), proxy_only=int(proxy[station]), nearby_stops=len(origins),
            connected_stops=len(set(connected)), unresolved_stops=len(set(uncertain)-set(connected)),
            nearest_confirmed_m=min((x["walk_m"] for x in transfer_rows
                if x["station_id"] == station and x["status"] == "connected"), default=None)))
    print(f"Transfer audit: {len(transfer_rows):,} entrance/stop pairs", flush=True)

    # Qualify a directed through ride only when every visit between board and alight
    # follows the GTFS shape. Store one shortest-transfer witness per pattern and board.
    supported_routes = defaultdict(set)
    linked = {}
    witnesses = []
    station_routes = defaultdict(set)
    uncertain_board = set()
    for f in source.GetLayerByName("bmtc_routes"):
        pid = f["pattern_id"]
        seq = sequences.get(pid, ())
        if not seq:
            continue
        rid = f["route_id"]
        alight_indices = [j for j, sid in enumerate(seq) if sid in confirmed or sid in possible]
        if not alight_indices:
            continue
        geom = f.GetGeometryRef()
        if geom is None:
            uncertain_board.update(seq[:max(alight_indices)])
            continue
        coords = np.asarray(geom.GetPoints())[:, :2]
        progress, offsets, breaks = route_projection(coords, np.asarray([all_bus[s] for s in seq]),
                                                      cfg["shape_order_tolerance_m"], cfg["shape_offset_m"])
        upstream = []
        for j, sid in enumerate(seq):
            if offsets[j] > cfg["shape_offset_m"]:
                upstream.clear()
                continue
            if breaks[j]:
                upstream.clear()
            if sid in confirmed:
                walk_m, station, gate = min(confirmed[sid])
                for i in upstream:
                    boarding = seq[i]
                    if boarding == sid or progress[j] <= progress[i] + 1:
                        continue
                    candidate = (walk_m, pid, boarding, sid, station, gate, i+1, j+1,
                                 progress[j]-progress[i], max(offsets[i:j+1]))
                    linked[boarding] = min(linked.get(boarding, candidate), candidate)
                    supported_routes[boarding].add(rid)
                    for _, station_id, _ in confirmed[sid]:
                        station_routes[station_id].add(rid)
                    if boarding in bus_lookup:
                        witnesses.append(dict(pattern_id=pid, route_id=rid, direction_id=f["direction_id"],
                            board_stop=boarding, alight_stop=sid, station_id=station, gate_id=gate,
                            board_order=i+1, alight_order=j+1, shape_m=finite(candidate[8]),
                            max_shape_offset_m=finite(candidate[9]), transfer_m=finite(walk_m)))
            if sid in possible:
                uncertain_board.update(seq[i] for i in upstream if seq[i] != sid)
            upstream.append(j)
    linked_mask = np.asarray([sid in linked for sid in bus_ids], dtype=bool)
    possible_board = np.asarray([sid in uncertain_board for sid in bus_ids], dtype=bool)
    for row in station_rows:
        route_count = len(station_routes[row["station_id"]])
        row["continuous_routes"] = route_count
        row["station_status"] = ("proxy_only" if row["proxy_only"] else "unresolved" if
            not route_count and row["unresolved_stops"] else "no_supported_route" if
            not route_count else "one_supported_route" if route_count == 1 else "multiple_supported_routes")
    print(f"Route continuity: {linked_mask.sum():,} qualifying stops; {len(witnesses):,} evidence records", flush=True)
    mode = {}
    groups = {
        "bus": (bus_xy, bs, bt, bus_xy[bs.edge < 0]),
        "metro": (gate_xy, gs, mt, np.vstack((gate_xy[gs.edge < 0],
                  np.asarray([stations[s][2] for s in stations if proxy[s]]).reshape(-1, 2)))),
        "linked": (bus_xy[linked_mask], bs.select(linked_mask), bt, bus_xy[possible_board | (linked_mask & (bs.edge < 0))]),
    }
    for name, (dest_xy, dest_snap, limit, unsure) in groups.items():
        straight = nearest(demand_xy, dest_xy)
        path = walk.distances_to(ds, dest_snap, nearby_limit)
        violations = np.flatnonzero(path < straight - 1e-6)
        if len(violations):
            worst = int(np.argmin(path - straight))
            raise ValueError((name, len(violations), worst, path[worst], straight[worst], demand_xy[worst], ds.edge[worst], ds.offset[worst]))
        mode[name] = (straight, path, classify(straight, path, limit, ds.edge >= 0, nearest(demand_xy, unsure)))
    status = {name: value[2] for name, value in mode.items()}
    direct, assisted, any_bus = (status[k] == 1 for k in ("metro", "linked", "bus"))
    metro_access = np.where(direct | assisted, 1, np.where((status["metro"] < 0) | (status["linked"] < 0), -1, 0))
    assert np.all(~assisted | any_bus)
    assert np.all(metro_access >= 0) or np.any((status["metro"] < 0) | (status["linked"] < 0))
    walking = np.maximum(np.clip(1 - mode["bus"][1] / bt, 0, 1),
                         np.clip(1 - mode["metro"][1] / mt, 0, 1))
    available = (any_bus.astype(float) + direct + assisted) / 3
    transfer = direct.astype(float)
    best_at_stop = np.asarray([linked[s][0] if s in linked else np.inf for s in bus_ids])
    for upper in (tt/4, tt/2, tt*3/4, tt):
        qualifying = best_at_stop <= upper
        reachable = walk.distances_to(ds, bs.select(qualifying), bt) <= bt + 1e-8
        transfer = np.maximum(transfer, reachable * (1 - upper/tt))
    index = sum(cfg["weights"][k] * v for k, v in
                (("walking", walking), ("availability", available), ("transfer", transfer)))
    index[(status["bus"] < 0) | (status["metro"] < 0) | (status["linked"] < 0)] = np.nan
    assert np.all((index[np.isfinite(index)] >= 0) & (index[np.isfinite(index)] <= 1))

    coverage_rows = []
    for name, values in mode.items():
        straight, path, state = values
        threshold = mt if name == "metro" else bt
        flags = {"Euclidean within limit": straight <= threshold,
                 "Network within limit": state == 1,
                 "Euclidean only, network exceeds limit": (straight <= threshold) & (state == 0),
                 "Euclidean only, network unresolved": (straight <= threshold) & (state == -1),
                 "Network status unresolved": state == -1}
        for label, selected in flags.items():
            coverage_rows.append(dict(mode=name, measure=label, threshold_m=threshold,
                cells=int(selected.sum()), approx_area_km2=area[selected].sum()/1e6,
                known_population=population[selected].sum(), nodata_cells=int((selected & ~known).sum())))
    for value, label in ((1, "Network direct or assisted"), (0, "Outside screened model coverage"), (-1, "Unresolved")):
        selected = metro_access == value
        coverage_rows.append(dict(mode="combined_metro", measure=label, threshold_m=None, cells=int(selected.sum()),
            approx_area_km2=area[selected].sum()/1e6, known_population=population[selected].sum(),
            nodata_cells=int((selected & ~known).sum())))
    for row in coverage_rows:
        row["known_population_pct"] = 100 * row["known_population"] / population.sum()
    stop_rows = [dict(stop_id=s, stop_name=bus_names[i], in_buffer=bus_buffer[i], snap_offset_m=finite(bs.offset[i]),
                    linked=int(s in linked), supported_routes=len(supported_routes[s]),
                    possible_connection=int(s in uncertain_board),
                    transfer_m=finite(best_at_stop[i])) for i, s in enumerate(bus_ids)]

    # Retain position alignment through the shared cell ID, and access NULL for uncertainty.
    cell_rows = []
    for i, key in enumerate(cell_ids):
        row = dict(cell_id=key, known_pop=float(population[i]) if known[i] else None,
                   area_m2=finite(area[i]), snap_m=finite(ds.offset[i]))
        for name, (straight, path, state) in mode.items():
            row[name + "_straight_m"] = finite(straight[i])
            row[name + "_network_m"] = finite(path[i])
            row[name + "_status"] = int(state[i])
        row.update(combined_status=int(metro_access[i]), walking=finite(walking[i]) if
                   status["bus"][i] >= 0 and status["metro"][i] >= 0 else None,
                   availability=finite(available[i]) if np.isfinite(index[i]) else None,
                   transfer=finite(transfer[i]) if status["metro"][i] >= 0 and status["linked"][i] >= 0 else None,
                   index_score=finite(index[i]))
        cell_rows.append(row)
    write_csv("stage3_coverage", coverage_rows)
    write_csv("stage3_stations", station_rows)
    write_csv("stage3_transfers", transfer_rows)
    write_csv("stage3_stop_connectivity", stop_rows)
    write_csv("stage3_route_witnesses", witnesses)
    write_csv("stage3_demand_access", cell_rows)
    allocation = {key: i for i, key in enumerate(cell_ids)}
    ward_stats = defaultdict(Counter)
    with sqlite3.connect(db_path) as sql:
        for ward, key, residents in sql.execute("SELECT ward_uid,cell_id,population FROM population_ward_allocation"):
            i = allocation[key]
            totals = ward_stats[ward]
            if residents is None:
                totals["nodata_shares"] += 1
                continue
            residents = float(residents)
            totals["known_pop"] += residents
            totals["bus_pop"] += residents * bool(any_bus[i])
            totals["direct_metro_pop"] += residents * bool(direct[i])
            totals["bus_assisted_pop"] += residents * bool(assisted[i])
            totals["combined_metro_pop"] += residents * bool(metro_access[i] == 1)
            totals["outside_metro_pop"] += residents * bool(metro_access[i] == 0)
            totals["unresolved_metro_pop"] += residents * bool(metro_access[i] < 0)
            if np.isfinite(index[i]):
                totals["index_weight"] += residents
                totals["index_weighted_sum"] += residents * index[i]
    ward_rows = []
    for f in source.GetLayerByName("wards"):
        uid = f["ward_uid"]
        totals = ward_stats[uid]
        keys = "known_pop bus_pop direct_metro_pop bus_assisted_pop combined_metro_pop outside_metro_pop unresolved_metro_pop nodata_shares".split()
        row = dict(ward_uid=uid, corporation=f["corporation"], ward_name=f["ward_name"])
        row.update({k: totals[k] for k in keys})
        row["combined_pct"] = 100*totals["combined_metro_pop"]/totals["known_pop"] if totals["known_pop"] else None
        row["avg_index"] = totals["index_weighted_sum"]/totals["index_weight"] if totals["index_weight"] else None
        row["avg_index_known_pop"] = totals["index_weight"]
        ward_rows.append(row)
    write_csv("stage3_wards", ward_rows)
    assert np.isclose(sum(x["known_pop"] for x in ward_rows), population.sum(), atol=.002)
    assert np.isclose(sum(x["combined_metro_pop"] for x in ward_rows), population[metro_access == 1].sum(), atol=.002)
    city = source.GetLayerByName("study_area").GetNextFeature()
    assert np.isclose(sum(area), city.GetGeometryRef().GetArea(), rtol=3e-6)

    source = None
    spatial = [
        ("stage3_demand_access", "population_demand_cells", "cell_id", cell_rows),
        ("stage3_wards", "wards", "ward_uid", ward_rows),
        ("stage3_stations", "metro_stations", "station_id", station_rows),
        ("stage3_stop_connectivity", "bmtc_stops", "stop_id", stop_rows),
        ("stage3_transfers", None, None, transfer_rows),
        ("stage3_route_witnesses", None, None, witnesses),
        ("stage3_coverage", None, None, coverage_rows),
    ]
    persist_layers(spatial)
    summary = dict(demand_cells=len(cell_ids), known_population=float(population.sum()),
                   model_area_km2=float(area.sum()/1e6), nodata_cells=int((~known).sum()),
                   active_bus_patterns=len(active_patterns), analysed_bus_stops=len(bus_ids),
                   stops_beyond_buffer_for_transfer=len(bus_ids)-sum(bus_buffer), metro_stations=len(stations),
                   no_demand_snap=int(sum(ds.edge < 0)), no_bus_snap=int(sum(bs.edge < 0)),
                   no_gate_snap=int(sum(gs.edge < 0)), linked_stops=int(linked_mask.sum()),
                   candidate_transfers=len(transfer_rows), route_witnesses=len(witnesses),
                   station_status=dict(Counter(row["station_status"] for row in station_rows)),
                   transfer_status=dict(Counter(row["status"] for row in transfer_rows)),
                   nonnull_index=int(np.isfinite(index).sum()))
    (validation / "stage3_summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2), flush=True)


def persist_layers(specs):
    db = ogr.Open(str(db_path), update=1)
    for name, original, key, rows in specs:
        previous = db.GetLayerByName(name)
        if previous is not None:
            db.DeleteLayer([db.GetLayerByIndex(i).GetName() for i in range(db.GetLayerCount())].index(name))
        source = db.GetLayerByName(original) if original else None
        layer = db.CreateLayer(name, source.GetSpatialRef() if source else None,
                               source.GetGeomType() if source else ogr.wkbNone)
        for field in rows[0]:
            types = {type(row[field]) for row in rows if row[field] is not None}
            kind = (ogr.OFTInteger if types and all(issubclass(t, (int, np.integer)) for t in types) else
                    ogr.OFTReal if types and all(issubclass(t, (float, int, np.number)) for t in types) else ogr.OFTString)
            layer.CreateField(ogr.FieldDefn(field, kind))
        definition = layer.GetLayerDefn()
        layer.StartTransaction()
        if source:
            keyed = {row[key]: row for row in rows}
            for feature in source:
                row = keyed.get(feature[key])
                if row is None:
                    continue
                result = ogr.Feature(definition)
                result.SetGeometry(feature.GetGeometryRef())
                for field, value in row.items():
                    if value is not None:
                        result.SetField(field, value.item() if isinstance(value, np.generic) else value)
                layer.CreateFeature(result)
        else:
            for row in rows:
                result = ogr.Feature(definition)
                for field, value in row.items():
                    if value is not None:
                        result.SetField(field, value.item() if isinstance(value, np.generic) else value)
                layer.CreateFeature(result)
        layer.CommitTransaction()
    db = None


if __name__ == "__main__":
    build()
