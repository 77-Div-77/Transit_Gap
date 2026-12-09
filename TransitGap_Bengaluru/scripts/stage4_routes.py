"""Score service options using the Stage 3 graph, calendars and route witnesses."""
from collections import defaultdict
from pathlib import Path
import csv
import json
import sqlite3
import sys
from zipfile import ZipFile

import numpy as np
from osgeo import ogr
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.stage3 import active_services
from src.network import Network

cfg = json.loads(Path("config/project.json").read_text())
folder = Path(cfg["out"])
database = folder / "TransitGap.gpkg"
tables = Path("results/tables")
ogr.UseExceptions()


def run():
    with ZipFile(Path(cfg["raw"]) / "bmtc.zip") as archive:
        services = active_services(archive)
    with sqlite3.connect(f"file:{database}?mode=ro", uri=True) as db:
        patterns = {p for p, service in db.execute("SELECT DISTINCT pattern_id,service_id FROM bmtc_trips")
                    if service in services}
        routes = defaultdict(set)
        ordered = db.execute("""SELECT s.pattern_id, s.stop_id, r.route_id
            FROM bmtc_route_stop s JOIN bmtc_routes r USING(pattern_id)
            ORDER BY s.pattern_id, s.stop_order DESC""")
        previous = None
        for pid, stop, route in ordered:
            # Skip the final visit because there is no onward ride.
            if pid == previous and pid in patterns:
                routes[stop].add(route)
            previous = pid
        demand = db.execute("""SELECT p.cell_id,p.demand_x,p.demand_y,a.bus_status,a.linked_status
            FROM population_demand_cells p JOIN stage3_demand_access a USING(cell_id)
            ORDER BY p.fid""").fetchall()
        linked = defaultdict(set)
        for stop, rid in db.execute("SELECT DISTINCT board_stop,route_id FROM stage3_route_witnesses"):
            linked[stop].add(rid)
    source = ogr.Open(str(database))
    stops = [(f["stop_id"], f.GetGeometryRef().GetPoint_2D(), f["transfer_m"])
             for f in source.GetLayerByName("stage3_stop_connectivity")]
    xy = np.array([r[1:3] for r in demand])
    points = np.array([s[1] for s in stops])
    network = Network(folder / "pedestrian_graph.npz")
    origins = network.snap(xy, cfg["walking_snap_m"]["demand"])
    destinations = network.snap(points, cfg["walking_snap_m"]["bus"])
    limit = cfg["bus_m"]
    index = cKDTree(xy)
    by_cell = defaultdict(set)
    best = {}
    seen = set()
    with (tables / "stage4_stop_routes.csv").open("w", newline="") as file:
        out = csv.writer(file, lineterminator="\n")
        out.writerow(["stop_id","route_id","metro_connected"])
        for j, (sid, point, transfer) in enumerate(stops):
            assert linked[sid] <= routes[sid]
            out.writerows((sid, route, int(route in linked[sid])) for route in sorted(routes[sid]))
            ids = np.asarray(index.query_ball_point(point, limit + 1e-7), dtype=int)
            if not ids.size or destinations.edge[j] < 0:
                continue
            walked = network.distances_to(origins.select(ids), destinations.select([j]), limit, local=True)
            for i, distance in zip(ids, walked):
                if not np.isfinite(distance):
                    continue
                seen.add(i)
                by_cell[i].update(routes[sid])
                if transfer is not None:
                    assert linked[sid] and transfer <= cfg["transfer_m"] + 1e-6
                    option = (transfer, round(float(distance), 4), sid)
                    if i not in best or option < best[i]:
                        best[i] = option
    with (tables / "stage4_cell_services.csv").open("w",newline="") as file:
        out = csv.writer(file,lineterminator="\n")
        out.writerow(["cell_id","route_count","best_transfer_m","board_walk_m","board_stop"])
        for i, (key, x, y, bus, assisted) in enumerate(demand):
            assert (i in seen) == (bus == 1), key
            assert (i in best) == (assisted == 1), key
            out.writerow((key,len(by_cell[i]),*best.get(i,(None,None,None))))
    print(len(demand), "cells checked against Stage 3,",len(seen),"with a bus,",len(best),"with onward transfers")


if __name__ == "__main__":
    run()
