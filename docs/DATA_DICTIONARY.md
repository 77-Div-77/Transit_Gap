# Stage 2 data dictionary

All geometry columns in TransitGap.gpkg use EPSG:32643 with metre units. The separate TIFF remains EPSG:4326 on its original WorldPop grid. Source names and identifiers retain the source spelling.

| Layer or table | Keys and analytical fields |
|---|---|
| study_area, analysis_buffer | Dissolved union of five corporations. The analysis buffer extends 2,000 m beyond it. |
| corporations | corporation is the name. See wards.corp_id for the corresponding source code. |
| wards | ward_uid is GBA25-CC-NNN. corp_id and ward_no retain the source corporation and ward numbers. ward_name is the source name. |
| bmtc_stops | stop_id is the GTFS key. stop_code and stop_name are source values. in_city and in_buffer are binary spatial flags. |
| bmtc_routes | pattern_id is a hash of the route, direction, source shape and ordered stops. route_id joins to bmtc_routes_catalog. direction_id and shape_id come from GTFS. geom_status records source shape availability. local_pattern flags patterns that serve a buffered stop. |
| bmtc_route_stop | pattern_id and stop_order identify each ordered visit. stop_id joins to bmtc_stops. A stop can appear on the same pattern more than once. |
| bmtc_trips | trip_id joins back to raw GTFS departure records. pattern_id and service_id retain the spatial pattern and service calendar key. |
| bmtc_routes_catalog | route_id, short_name and long_name preserve official-style route identifiers and names from the unofficial feed. |
| metro_stations | station_id is a GTFS parent key. lines lists corridor IDs. interchange and proxy_needed are 0/1 text fields. |
| metro_entrances | gate_id points join to station_id. gate_name is the source label. |
| metro_lines | line_id and line_name identify each corridor. shape_id is the longest valid source GTFS trip shape used to represent the corridor. |
| pedestrian_nodes, road_nodes | node_id indexes the graph array. component labels weak connectivity within the mode. degree counts incident segments. level and barrier preserve the topology screen. |
| pedestrian_edges, road_network | edge_id indexes the graph row. u and v index endpoints. length_m is projected segment length. direction is +1 along u→v, −1 in reverse, 0 both ways. source_fid references roads in the Stage 1 GeoPackage. osm_id and highway identify the original way. Access fields capture selected tags. Turn restrictions remain unverified. |
| network_controls | Original projected crossing, control and barrier features from the Stage 1 extract. |
| population_demand_cells | cell_id embeds national raster row and column. population is the original cell count. allocated_population is the known count times in_city_fraction. demand_x and demand_y are an interior representative point of the cell's in-city intersection. is_nodata flags unknown counts, stored as NULL. The polygon is the full original cell. |
| population_ward_allocation | One row for each positive ward-cell share. population is the cell count times cell_fraction. NULL represents unknown. Summing known rows by ward lazily reproduces the ward totals. |
| dataset_metadata | Layer family, source reference and scope. Details and original checksums are in docs/DATA_SOURCES.md and the Stage 1 source manifest. |

Each NPZ has xy (projected coordinates), edges (zero-based node pairs), length_m, component and direction. Graphs preserve multiple segments between a node pair. If building a sparse distance matrix, use the shortest eligible edge in each direction. Summing parallel weights changes shortest paths.

## Stage 3 layers and tables

| Output | Interpretation |
|---|---|
| stage3_demand_access | Native-cell geometry and access at the cell representative. Status 1 is within threshold, 0 is outside screened coverage and −1 is unresolved. NULL path indicates an unmatched location or no modelled path within 2 km. |
| stage3_wards | Population allocation, mode-specific coverage, unique combined coverage and weighted index. |
| stage3_stations, stage3_transfers | Station results and entrance/stop distance evidence. Station-point proxies have a distinct status. |
| stage3_stop_connectivity, stage3_route_witnesses | Bus stop snapping and linkage, with active route and ordered boarding and alighting evidence. Station route counts use all supported gate matches. |
| stage3_coverage | Population and area by mode and reporting class. |
| stage3_buffer_bus, stage3_buffer_metro, stage3_buffer_linked | Dissolved radius polygons clipped to the study area. |
