"""Run network fixtures and validate the completed citywide results."""
import os
from pathlib import Path
import sqlite3
import sys
from tempfile import TemporaryDirectory

import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.stage3 import classify, route_projection
from src.network import Network


def algorithm_checks():
    with TemporaryDirectory() as folder:
        path = Path(folder) / "fixture.npz"
        np.savez(path, xy=np.array([[0, 0], [100, 0], [400, 0], [410, 1], [420, 1]], dtype=float),
                 edges=np.array([[0, 1], [1, 2], [3, 4], [0, 1]]),
                 length_m=np.array([100., 300., 10., 100.]), direction=np.array([1, 1, 0, 1]))
        graph = Network(path)
        source = graph.snap(np.array([[0., 0.], [400., 0.], [420., 1.], [25., .6], [700., 0.]]), 4)
        target = graph.snap(np.array([[400., 0.], [0., 0.], [35., .7]]), 4)
        assert np.isclose(source.offset[3], .6)
        assert np.isclose(target.offset[2], .7)
        distance = graph.distances_to(source, target.select([0]), 600)
        assert np.isclose(distance[0], 400) and distance[1] < 1e-8
        assert np.all(np.isinf(distance[[2, 4]]))
        assert np.isinf(graph.distances_to(source.select([1]), target.select([1]), 600)[0])
        for local in (True, False):
            assert np.isclose(graph.distances_to(source.select([3]), target.select([2]), 600, local=local)[0], 11.3)
        state = classify(np.array([400., 399., 400., 401., 100.]),
                         np.array([400., 400.2, np.inf, np.inf, 100.]),
                         400, np.array([True, True, False, False, True]), np.full(5, np.inf))
        np.testing.assert_array_equal(state, [1, 0, -1, 0, 1])
        # Identical spatial proximity provides no evidence of forward travel.
        shape = np.array([[0., 0.], [400., 0.]])
        _, off, breaks = route_projection(shape, np.array([[350., 0.], [50., 0.]]), 35, 100)
        assert off == [0., 0.] and breaks == [False, True]
        # An isolated location near a stop with a valid but unrelated service stays outside linkage.
        states = classify(np.array([25.]), np.array([40.]), 400, np.array([True]), np.array([np.inf]))
        unrelated = classify(np.array([620.]), np.array([800.]), 400, np.array([True]), np.array([np.inf]))
        assert states[0] == 1 and unrelated[0] == 0


def city_checks():
    with sqlite3.connect("file:data/processed/TransitGap.gpkg?mode=ro", uri=True) as c:
        assert c.execute("PRAGMA quick_check").fetchone()[0] == "ok"
        assert c.execute("SELECT count(*) FROM stage3_wards").fetchone()[0] == 369
        assert c.execute("SELECT count(*) FROM stage3_stations").fetchone()[0] == 88
        assert c.execute("SELECT count(*) FROM stage3_demand_access").fetchone()[0] == 86978
        invalid = c.execute("""
            SELECT count(*) FROM stage3_demand_access
            WHERE (linked_status=1 AND bus_status<>1)
            OR (combined_status=1 AND metro_status<>1 AND linked_status<>1)
            OR (combined_status<>1 AND (metro_status=1 OR linked_status=1))
            OR index_score NOT BETWEEN 0 AND 1
            OR (index_score IS NOT NULL AND (metro_status<0 OR linked_status<0 OR bus_status<0))
            OR (bus_network_m+0.001<bus_straight_m)
            OR (metro_network_m+0.001<metro_straight_m)
            OR (linked_network_m+0.001<linked_straight_m)
        """).fetchone()[0]
        assert invalid == 0, invalid
        assert c.execute("""
            SELECT count(*) FROM stage3_route_witnesses AS w
            LEFT JOIN bmtc_route_stop AS a ON a.pattern_id=w.pattern_id AND a.stop_order=w.board_order AND a.stop_id=w.board_stop
            LEFT JOIN bmtc_route_stop AS b ON b.pattern_id=w.pattern_id AND b.stop_order=w.alight_order AND b.stop_id=w.alight_stop
            LEFT JOIN stage3_transfers AS t ON t.station_id=w.station_id AND t.gate_id=w.gate_id
                  AND t.stop_id=w.alight_stop AND t.status='connected'
            WHERE a.stop_id IS NULL OR b.stop_id IS NULL OR t.stop_id IS NULL
                OR w.board_order>=w.alight_order OR w.transfer_m>400.0001
        """).fetchone()[0] == 0
        direct, bus, intersection, unique = c.execute("""
            SELECT sum(CASE WHEN metro_status=1 THEN known_pop ELSE 0 END),
                   sum(CASE WHEN linked_status=1 THEN known_pop ELSE 0 END),
                   sum(CASE WHEN metro_status=1 AND linked_status=1 THEN known_pop ELSE 0 END),
                   sum(CASE WHEN combined_status=1 THEN known_pop ELSE 0 END) FROM stage3_demand_access
        """).fetchone()
        assert abs(direct+bus-intersection-unique) < 1e-5
        assert intersection > 0
        ward_split = c.execute("""
            SELECT sum(abs(known_pop-combined_metro_pop-outside_metro_pop-unresolved_metro_pop))
            FROM stage3_wards
        """).fetchone()[0]
        assert ward_split < 1e-5
        for mode in ("bus", "metro", "linked"):
            count = c.execute(f"SELECT count(*) FROM stage3_buffer_{mode}").fetchone()[0]
            assert count == 1
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from qgis.core import QgsApplication, QgsProject
    app = QgsApplication([], False)
    app.initQgis()
    project = QgsProject.instance()
    assert project.read(str(Path("qgis/TransitGap_Bengaluru.qgz").resolve()))
    assert project.crs().authid() == "EPSG:32643"
    assert len(project.layoutManager().layouts()) == 11
    assert all(layer.isValid() for layer in project.mapLayers().values())
    assert len(list(Path("maps").glob("*.pdf"))) == 11
    print("PASS city coverage, route witnesses, unique population, QGIS layers and layouts")
    project.clear()


if __name__ == "__main__":
    algorithm_checks()
    print("PASS fractional snapping, exact boundary, direction, disconnection and unrelated stops")
    if "--algorithms-only" not in sys.argv:
        city_checks()
