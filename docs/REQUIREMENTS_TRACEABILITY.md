# Requirements and evidence

| Requirement | Status | Evidence and boundary |
|---|---|---|
| Audit team source and attach OSM | Validated | Pinned team repository, comparison with earlier ZIP, OSM checksum and file manifest |
| Common CRS and ward geography | Validated | EPSG:32643, 369 keyed wards, geometry and overlap checks |
| BMTC and Namma Metro | Implemented | Dated GTFS, route shapes and gates, structural and calendar checks. Actual operations need independent confirmation. |
| Walking accessibility | Validated against model tests | 400 m bus and 800 m metro, Euclidean and network access, area and population comparisons |
| Bus–metro transfer and continuity | Validated against model tests | 400 m directed transfers, active ordered route witnesses, station and unresolved statuses |
| Accessibility index and ward comparisons | Implemented | Demand-cell index and population-weighted outputs, including initial Kundalahalli comparison |
| Feeder optimization, sensitivity, field checks and presentation | Pending | Stage 3 evidence is available for these later tasks |
