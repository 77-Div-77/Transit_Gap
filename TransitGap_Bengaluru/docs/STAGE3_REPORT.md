# TransitGap Bengaluru
## Stage 3 walking accessibility and bus–metro connectivity

Of **6,048,447 modelled residents** with known raster counts, **3,039,444 (50.3%)** have either a direct walk to a mapped metro entrance or a qualifying bus ride. **1,056,914 (17.5%)** are outside screened coverage and **1,952,089 (32.3%)** remain unresolved. The estimates cover 86,978 demand cells. Population counts are missing for 2,562 of those cells.

## Coverage compared

Population percentages use the same known-population denominator across modes. The unresolved column can overlap the Euclidean column. Cross-mode coverage overlaps and the combined result counts each cell once. Approximate network areas assign each in-city cell share to its representative point's classification. Euclidean areas come from dissolved clipped buffers approximating circles at 24 segments per quadrant.

| Service | Limit | Euclidean population | Network population | Unresolved population | Euclidean area (km²) | Network area (km², approx.) |
|---|---:|---:|---:|---:|---:|---:|
| Any active bus | 400 m | 82.8% | 51.5% | 8.4% | 525.5 | 295.1 |
| Direct metro walk | 800 m | 20.2% | 7.8% | 7.3% | 120.1 | 42.6 |
| Bus with an onward metro connection | 400 m | 79.8% | 48.2% | 32.6% | 500.3 | 274.4 |

## Bus–metro transfer screen

The baseline uses a weekday service snapshot dated 9 December 2026. A candidate transfer has an active bus stop within 400 m straight-line of a mapped entrance. The route screen then requires a walk of at most 400 m from the bus alighting point to that entrance. A boarding stop qualifies if it appears strictly earlier in the same active GTFS pattern and the intervening visits align with the same directed shape. For the gate screen, active stops within 400 m of stations or gates were included even beyond the general 2 km city buffer. The separate 400 m transfer limit is a planning assumption for a short walk between services.

- 1,603 stop–entrance or stop–proxy pairs were screened. 647 met the walking limit, 414 had a modelled walk above the limit, 493 had no modelled path within the search distance, 8 had an unsupported snap and 41 were proximity checks against a station proxy.
- 3,699 active boarding stops have at least one supported route sequence and transfer. Supporting trip direction and stop orders are in the route evidence table.
- 76 stations have at least two supported routes, 0 have one, 7 have station-point evidence only and 5 have unresolved transfers with zero supported routes. Station counts describe this model and weekday feed.
- Unresolved stations include Peenya, Seetharampalya, Singayyanapalya, Pattanagere, Kengeri Bus Terminal.
- Stations with zero supported routes and no unresolved in-range pair in the model include none in this run.

## Differences across corporations and wards

| Corporation | Known modelled residents | Combined metro access | Outside screened coverage | Unresolved |
|---|---:|---:|---:|---:|
| Central | 731,869 | 57.9% | 12.3% | 29.9% |
| East | 1,209,144 | 33.0% | 33.1% | 33.9% |
| North | 1,301,185 | 45.7% | 19.7% | 34.6% |
| South | 1,313,252 | 52.7% | 13.2% | 34.1% |
| West | 1,492,997 | 62.3% | 9.2% | 28.5% |

| Wards with the most residents outside screened coverage | Estimated residents outside | Combined metro access | Unresolved |
|---|---:|---:|---:|
| 20 - Sampigehalli (North) | 23,746 | 26.8% | 30.2% |
| 37 - Kundalahalli (East) | 23,737 | 22.7% | 25.7% |
| 46 - Yamalur (East) | 23,338 | 12.8% | 7.1% |
| 21 - Kogilu (North) | 22,783 | 31.7% | 33.8% |
| 38 - Whitefield (East) | 21,036 | 24.8% | 24.4% |

Kundalahalli, GBA25-03-037 in East, has 23,737 estimated residents outside screened coverage and 25.7% unresolved. It is a candidate for later pilot screening given the ward result and the team's existing Kundalahalli network extracts. The paired-stop CSVs are from the earlier network and support an investigation of connectivity differences. Final pilot selection and a feasible feeder scenario require the subsequent road and boarding checks.

## Model and checks

- Walking uses the directed OSM graph in EPSG:32643. Demand, bus stops and entrances snap to the nearest segment within 75 m, 45 m and 45 m respectively. Path length includes perpendicular connectors and fractional edge travel. A 2,000 m search cap supports distance diagnostics and covers every primary threshold. Paths between bus stops and gates also respect walking direction. Exactly 400 m or 800 m qualifies for the corresponding threshold.
- The accessibility index weights walking proximity 0.50, scheduled service availability 0.30 and transfer convenience 0.20. Walking is the better of the two threshold-normalized bus and direct metro distances. Availability is the fraction of bus, direct metro and qualifying bus-assisted modes available. Transfer is 1 for direct walking and otherwise uses the best reachable 100, 200, 300 or 400 m transfer band, scored at the band's upper limit. There is no frequency term. Population weights apply only in aggregation.
- 12,275 demand locations, 60 stops and 1 entrances did not snap within tolerance. The index is available for 55,657 cells. A missing path near a target, an unmatched relevant point or a station-point proxy can leave coverage unresolved. Zero and unresolved have separate codes. NoData is separate from both.
- Validation covers fractional offsets, threshold equality, one-way direction, a disconnected path, an unrelated nearby stop, ordered route joins, straight-line lower bounds, area conservation, unique population and QGIS reopening. Scheduled presence, road access, crossing safety, current gate hours and actual service require independent confirmation. Point-to-network connectors and sub-cell population placement are model assumptions.

## Deliverables

The QGIS project includes 11 editable layouts. Stage 3 adds three Euclidean comparisons, a combined metro access map, station connectivity and the index. The GeoPackage includes the corresponding coverage layers and evidence tables. See **README.md** for opening and reproduction, **GITHUB_BASELINE.md** for the pinned source, and **results/validation** for checks.
