"""Build the Stage 3 handover from checked CSV and JSON outputs."""
from collections import defaultdict
import csv
import json
from pathlib import Path

tables = Path("results/tables")

def read(key):
    with (tables / f"stage3_{key}.csv").open() as f:
        return list(csv.DictReader(f))

cov = {(r["mode"], r["measure"]): r for r in read("coverage")}
wards = read("wards")
stations = read("stations")
area = {r["mode"]: float(r["clipped_union_area_km2"]) for r in read("dissolved_buffer_area")}
summary = json.loads(Path("results/validation/stage3_summary.json").read_text())
transfers = summary["transfer_status"]
by_corp = defaultdict(lambda: defaultdict(float))
for row in wards:
    for key in ("known_pop", "combined_metro_pop", "outside_metro_pop", "unresolved_metro_pop"):
        by_corp[row["corporation"]][key] += float(row[key])

def num(row, key):
    return float(row[key])

def people(row, key):
    return f"{num(row,key):,.0f}"

def percent(row, key):
    return f"{num(row,key)/num(row,'known_pop'):.1%}"

modes = []
for key, label, meters in [("bus","Any active bus",400), ("metro","Direct metro walk",800), ("linked","Bus with an onward metro connection",400)]:
    eu = cov[key,"Euclidean within limit"]
    net = cov[key,"Network within limit"]
    unresolved = cov[key,"Network status unresolved"]
    modes.append(f"| {label} | {meters} m | {float(eu['known_population_pct']):.1f}% | "
                 f"{float(net['known_population_pct']):.1f}% | {float(unresolved['known_population_pct']):.1f}% | "
                 f"{area[key]:.1f} | {float(net['approx_area_km2']):.1f} |")
comb = cov["combined_metro","Network direct or assisted"]
outside = cov["combined_metro","Outside screened model coverage"]
unknown = cov["combined_metro","Unresolved"]
coverage = (f"Of **{summary['known_population']:,.0f} modelled residents** with known raster counts, "
            f"**{people(comb,'known_population')} ({float(comb['known_population_pct']):.1f}%)** have either a direct walk to a mapped metro entrance or a qualifying bus ride. "
            f"**{people(outside,'known_population')} ({float(outside['known_population_pct']):.1f}%)** are outside screened coverage and "
            f"**{people(unknown,'known_population')} ({float(unknown['known_population_pct']):.1f}%)** remain unresolved. "
            f"The estimates cover {summary['demand_cells']:,} demand cells. Population counts are missing for {summary['nodata_cells']:,} of those cells.")
corp_lines = []
for corp, values in sorted(by_corp.items()):
    corp_lines.append(f"| {corp} | {people(values,'known_pop')} | {percent(values,'combined_metro_pop')} | "
                      f"{percent(values,'outside_metro_pop')} | {percent(values,'unresolved_metro_pop')} |")
worst = sorted(wards,key=lambda row: -num(row,"outside_metro_pop"))[:5]
priority = "\n".join(f"| {r['ward_name']} ({r['corporation']}) | {people(r,'outside_metro_pop')} | "
                     f"{percent(r,'combined_metro_pop')} | {percent(r,'unresolved_metro_pop')} |" for r in worst)
unresolved_stations = ", ".join(r["station_name"] for r in stations if r["station_status"] == "unresolved")
no_stations = ", ".join(r["station_name"] for r in stations if r["station_status"] == "no_supported_route")
pilot = next(row for row in wards if row["ward_uid"] == "GBA25-03-037")
status = summary["station_status"]
doc = f"""# TransitGap Bengaluru
## Stage 3 walking accessibility and bus–metro connectivity

{coverage}

## Coverage compared

Population percentages use the same known-population denominator across modes. The unresolved column can overlap the Euclidean column. Cross-mode coverage overlaps and the combined result counts each cell once. Approximate network areas assign each in-city cell share to its representative point's classification. Euclidean areas come from dissolved clipped buffers approximating circles at 24 segments per quadrant.

| Service | Limit | Euclidean population | Network population | Unresolved population | Euclidean area (km²) | Network area (km², approx.) |
|---|---:|---:|---:|---:|---:|---:|
{chr(10).join(modes)}

## Bus–metro transfer screen

The baseline uses a weekday service snapshot dated 9 December 2026. A candidate transfer has an active bus stop within 400 m straight-line of a mapped entrance. The route screen then requires a walk of at most 400 m from the bus alighting point to that entrance. A boarding stop qualifies if it appears strictly earlier in the same active GTFS pattern and the intervening visits align with the same directed shape. For the gate screen, active stops within 400 m of stations or gates were included even beyond the general 2 km city buffer. The separate 400 m transfer limit is a planning assumption for a short walk between services.

- {summary['candidate_transfers']:,} stop–entrance or stop–proxy pairs were screened. {transfers.get('connected',0):,} met the walking limit, {transfers.get('over_limit',0):,} had a modelled walk above the limit, {transfers.get('no_path_within_search',0):,} had no modelled path within the search distance, {transfers.get('unsupported_snap',0):,} had an unsupported snap and {transfers.get('station_point_proxy',0):,} were proximity checks against a station proxy.
- {summary['linked_stops']:,} active boarding stops have at least one supported route sequence and transfer. Supporting trip direction and stop orders are in the route evidence table.
- {status.get('multiple_supported_routes',0)} stations have at least two supported routes, {status.get('one_supported_route',0)} have one, {status.get('proxy_only',0)} have station-point evidence only and {status.get('unresolved',0)} have unresolved transfers with zero supported routes. Station counts describe this model and weekday feed.
- Unresolved stations include {unresolved_stations or 'none in this run'}.
- Stations with zero supported routes and no unresolved in-range pair in the model include {no_stations or 'none in this run'}.

## Differences across corporations and wards

| Corporation | Known modelled residents | Combined metro access | Outside screened coverage | Unresolved |
|---|---:|---:|---:|---:|
{chr(10).join(corp_lines)}

| Wards with the most residents outside screened coverage | Estimated residents outside | Combined metro access | Unresolved |
|---|---:|---:|---:|
{priority}

Kundalahalli, GBA25-03-037 in East, has {people(pilot,'outside_metro_pop')} estimated residents outside screened coverage and {percent(pilot,'unresolved_metro_pop')} unresolved. It is a candidate for later pilot screening given the ward result and the team's existing Kundalahalli network extracts. The paired-stop CSVs are from the earlier network and support an investigation of connectivity differences. Final pilot selection and a feasible feeder scenario require the subsequent road and boarding checks.

## Model and checks

- Walking uses the directed OSM graph in EPSG:32643. Demand, bus stops and entrances snap to the nearest segment within 75 m, 45 m and 45 m respectively. Path length includes perpendicular connectors and fractional edge travel. A 2,000 m search cap supports distance diagnostics and covers every primary threshold. Paths between bus stops and gates also respect walking direction. Exactly 400 m or 800 m qualifies for the corresponding threshold.
- The accessibility index weights walking proximity 0.50, scheduled service availability 0.30 and transfer convenience 0.20. Walking is the better of the two threshold-normalized bus and direct metro distances. Availability is the fraction of bus, direct metro and qualifying bus-assisted modes available. Transfer is 1 for direct walking and otherwise uses the best reachable 100, 200, 300 or 400 m transfer band, scored at the band's upper limit. There is no frequency term. Population weights apply only in aggregation.
- {summary['no_demand_snap']:,} demand locations, {summary['no_bus_snap']:,} stops and {summary['no_gate_snap']:,} entrances did not snap within tolerance. The index is available for {summary['nonnull_index']:,} cells. A missing path near a target, an unmatched relevant point or a station-point proxy can leave coverage unresolved. Zero and unresolved have separate codes. NoData is separate from both.
- Validation covers fractional offsets, threshold equality, one-way direction, a disconnected path, an unrelated nearby stop, ordered route joins, straight-line lower bounds, area conservation, unique population and QGIS reopening. Scheduled presence, road access, crossing safety, current gate hours and actual service require independent confirmation. Point-to-network connectors and sub-cell population placement are model assumptions.

## Deliverables

The QGIS project includes 11 editable layouts. Stage 3 adds three Euclidean comparisons, a combined metro access map, station connectivity and the index. The GeoPackage includes the corresponding coverage layers and evidence tables. See **README.md** for opening and reproduction, **GITHUB_BASELINE.md** for the pinned source, and **results/validation** for checks.
"""
Path("docs/STAGE3_REPORT.md").write_text(doc)
