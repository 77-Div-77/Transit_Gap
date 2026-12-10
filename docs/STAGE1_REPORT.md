# Stage 1 audit and handover
**TransitGap Bengaluru • 9 December 2026 • Ready for data preparation with documented limitations**

The working package opens offline. The data audit covers 101 manifest records including archive containers, vector layers, rasters, service tables and derived data. See README.md for reproduction. The GitHub snapshot was preserved unchanged. Its master opened with 72 of 78 valid sources. The new project is separate.

## Study area
Five GBA corporations, 369 unique ward keys. Central 63, East 50, North 72, South 72 and West 112. The legacy 368 included 111 in West. 29 invalid polygons corrected on a working copy. Dissolved area 717.210 km². Summed area exceeds union by 0.055 m². Official notices support the counts. Geometry comes from a secondary mirror.

## Transit
- BMTC feed dated 4 December 2026 through 4 December 2027. 10,171 stops, 5,005 routes, 67,343 trips, 8,657 shapes and 2,126,568 ordered stop times. 62,800 trips match the Wednesday calendar. No calendar_dates file is supplied. No tested ID, relationship or sequence errors. 4,649 stops intersect the city and 5,342 intersect its 2 km buffer.
- Metro feed dated 5 December 2026 through 5 December 2027. Purple 37, Green 32, Yellow 16 and Pink 6 memberships yield 88 distinct stations after three shared interchanges. The 235 linked entrances serve 81 stations. Seven proxies are listed in spatial.json. OSM's 237 candidate gates are independent evidence. Use only the opened Pink segment. Neither feed warrants frequency estimates.
- BBBike extract created 1 December 2026. 210,154 highway lines and 25,800 control points in the buffered envelope. The candidate graph has 586,328 vertices and 661,706 segments. Routing remains untested.

## Population
WorldPop 2025 constrained R2025A v1. Native WGS84 grid, three arc seconds, people per pixel. The lossless window has 436 columns and 417 rows. NoData is -99999.0. All 369 wards have pixel centres. Of 85,932 centres in the city, 2,469 carry NoData. This is a spatial-support check only. The legacy West files sum to about 1.20 million and 2.19 million across their respective valid pixels. They cannot be treated as equivalent.

## Handover
Start with the new ward keys and full route sequences. Review gates, access rules, crossings and snap distances before measuring paths. Confirm current station names and exact boundary geometry against official exports where available. Source commit and comparison with the prior team ZIP are in GITHUB_BASELINE.md. Use docs/DATA_SOURCES.md for attribution and docs/KNOWN_LIMITATIONS.md for checks. No feeder result or field validation is claimed.
