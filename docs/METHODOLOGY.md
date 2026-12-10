# Data preparation

Use GBA25-CC-NNN within the final geography. CC is the zero-padded corporation ID, NNN the local ward number. Historical BBMP was a different administrative system. Even the team's five-corporation GBA layer matches an earlier 368-ward count. Its dissolved footprint differs from the replacement by only 0.04044 km², but internal boundaries can change. Recompute all ward summaries from spatial inputs. Never append a fictitious 112th West polygon or transfer totals by name.

PyQGIS converts the secondary GeoJSON from longitude/latitude to EPSG:32643, repairs invalid polygons, checks positive areas, dissolves the five corporations and builds a 2 km study buffer. The overlap check compares summed polygon area to union area. It cannot certify official vertices or detect every interior gap. The buffer exceeds the 800 m walking limit and retains nearby external stops. Keep complete GTFS trip sequences and the larger OSM archive for longer feeder paths.

Use bus stop_id → stop_times → trip_id → trips → route_id and shape_id. Order by numeric stop_sequence within each trip. Check direction and downstream transfer stops before calling a route metro-connected. The 454-stop legacy export has a much smaller footprint than v2. The older bus files contain name lists and multiple patterns per route. Do not join on names or assume all old IDs persist. See results/tables/bus_versions.csv. Calendar activation records scheduled possibilities only.

Metro station IDs come from parents of served platforms. Use entrances by station_id and only use the station point when proxy_needed is 1. Separate OSM gates are a cross-check, never additive. Twelve route relations include directions and short turns on four corridors. Do not sum their lengths. Interchange counts use distinct lines at a parent station.

The road layer retains highway tags and other_tags in the rectangular envelope around the buffer. Controls include crossings, barriers, signals, stop and give-way points. junction_candidates.csv counts repeated road coordinates, including repeated positions on one line. walk_candidates.npz indexes unique projected vertices with zero-based IDs. Each consecutive vertex pair stores a reference to the road feature and a Euclidean segment length in metres. The script excludes explicit access bans and several unsuitable classes. It does not join arbitrary crossing lines. Coincident coordinates still need bridge, level, gate and legal access review. Use the roads layer separately for motor vehicle feasibility.

WorldPop counts stay on the native grid. The validation rasterizes projected ward boundaries onto that grid by centre for a coverage check. NoData is unknown and zero is a valid count. Do not sum warped regional rasters or multiply counts by pixel area. The extent screen measures rectangular overlap only. It does not measure transport coverage.

## Stage 3 execution

See STAGE3_REPORT.md and config/project.json for the directed nearest-edge connectors, service-day and GTFS shape screen, 400 m gate transfers, index weights, population aggregation and unresolved states.
