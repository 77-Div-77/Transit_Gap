import json,csv
from pathlib import Path
def get(k):return json.load(open('results/validation/'+k+'.json'))
p=get('population');s=get('spatial');t=get('gtfs');n=get('network');g=get('topology')
count=len(list(csv.DictReader(open('data/metadata/source_manifest.csv'))))
r=f"""# Stage 1 audit and handover
**TransitGap Bengaluru • 9 December 2026 • Ready for data preparation with documented limitations**

The working package opens offline. The data audit covers {count} manifest records including archive containers, vector layers, rasters, service tables and derived data. See README.md for reproduction. The GitHub snapshot was preserved unchanged. Its master opened with {s['layers']-len(s['invalid'])} of {s['layers']} valid sources. The new project is separate.

## Study area
Five GBA corporations, 369 unique ward keys. Central 63, East 50, North 72, South 72 and West 112. The legacy 368 included 111 in West. Thirty or fewer repairs were needed, specifically {len(s['repairs'])} invalid polygons corrected on a working copy. Dissolved area {s['area_km2']:.3f} km². Summed area exceeds union by {s['overlap_m2']:.3f} m². Official notices support the counts. Geometry comes from a secondary mirror.

## Transit
- BMTC feed dated 4 December 2026 through 4 December 2027. {t['stops']['rows']:,} stops, {t['routes']['rows']:,} routes, {t['trips']['rows']:,} trips, {t['unique_shapes']:,} shapes and {t['stop_times']['rows']:,} ordered stop times. {t['active_trips']:,} trips match the Wednesday calendar. No calendar_dates file is supplied. No tested ID, relationship or sequence errors. {s['bus_inside']:,} stops intersect the city and {s['bus_stops']:,} intersect its 2 km buffer.
- Metro feed dated 5 December 2026 through 5 December 2027. Purple 37, Green 32, Yellow 16 and Pink 6 memberships yield 88 distinct stations after three shared interchanges. The 235 linked entrances serve 81 stations. Seven proxies are listed in spatial.json. OSM's {n['osm_gates']} candidate gates are independent evidence. Use only the opened Pink segment. Neither feed warrants frequency estimates.
- BBBike extract created 1 December 2026. {n['roads']:,} highway lines and {n['controls']:,} control points in the buffered envelope. The candidate graph has {g['nodes']:,} vertices and {g['segments']:,} segments. Routing remains untested.

## Population
WorldPop 2025 constrained R2025A v1. Native WGS84 grid, three arc seconds, people per pixel. The lossless window has {p['shape'][1]} columns and {p['shape'][0]} rows. NoData is {p['nodata']}. All {p['wards_with_cells']} wards have pixel centres. Of {p['centres']:,} centres in the city, {p['unknown']:,} carry NoData. This is a spatial-support check only. The legacy West files sum to about 1.20 million and 2.19 million across their respective valid pixels. They cannot be treated as equivalent.

## Handover
Start with the new ward keys and full route sequences. Review gates, access rules, crossings and snap distances before measuring paths. Confirm current station names and exact boundary geometry against official exports where available. Source commit and comparison with the prior team ZIP are in GITHUB_BASELINE.md. Use docs/DATA_SOURCES.md for attribution and docs/KNOWN_LIMITATIONS.md for checks. No feeder result or field validation is claimed.
"""
Path('docs/STAGE1_REPORT.md').write_text(r.replace('Thirty or fewer repairs were needed, specifically ',''))
