# Stage 5 | Restricted maximal covering

## Pilot and demand

Use Stage 4 ward totals, WorldPop 2025 fractional allocations, Stage 3 witnessed transfers and the directed OSM graphs in EPSG:32643. Shortlist the 20 largest confirmed gaps. Require an existing active stop, a road junction and an operational station with a preliminary transfer anchor within 5 km of the ward centroid. For each road node retain the first compatible connected transfer in ascending gate walk, stop ID and gate ID order. Require a road offset of at most 35 m and offset plus recorded walk at most 400 m. Distances to the centroid are a screening device only.

Rank eligible wards by 35 × gap / 24,000 + 25 × gap fraction + 15 × (1 − weighted A) + 10 × min(stations/3,1) + 5 × min(stops/10,1) + 5 × min(junctions/10,1) + 5 × snapped gap share. The rounded upper reference of 24,000 exceeds this snapshot's largest gap. These planning weights emphasize underserved residents and severity while rewarding multiple connection options. Junctions have three or more distinct neighbours on eligible primary, secondary or tertiary roads inside the ward within 6 km of the centroid. The score does not imply empirical calibration.

Use each positive ward allocation of a Stage 4 gap cell exactly once. Retain its original representative point even when a boundary cell centre lies across the ward line. Baseline-covered, unresolved and NoData population never enters the objective. Failed snaps remain unserved.

## Roads, service and pedestrian checks

Allow primary, secondary, tertiary and trunk roads, their link classes and busways for travel. Respect recorded direction, exclude barrier nodes and restrict explicit access, bus and motor vehicle tags to the allowlist in scripts/stage5.py. Missing permissions remain unverified. For boarding and transfer nodes require an incident primary, secondary or tertiary road. Recompute the terminal-to-gate walk using the actual road node and mapped entrance. The 400 m transfer limit applies independently of the initial 400 m walk.

Generate all active in-ward stop areas snapped to the nearest eligible road node, then all in-ward junction nodes, then other in-ward eligible road vertices within 6 km of the centroid. Prefer smaller offsets, then node ID within class. A candidate within 200 m of a retained site is rejected to reduce redundant proposals while allowing overlapping walks. Existing stops are represented by road nodes, with original stop IDs and offsets retained. The audit reports the first failed check. No existing stop area passed all checks.

Compute shortest directed paths by Dijkstra on reversed arcs seeded at each transfer node. Keep one path per origin and terminal under 7.5 km and at most 1.8 times endpoint separation. The length cap allows a local journey across the 5 km search area with 50% extra distance. The ratio separately limits circuitous short journeys. Excess distance compares with a chord, never a pre-existing route. The GTFS subset documents active shapes intersecting the ward. It does not establish an authorized diversion, so model a standalone inbound service. There is no reverse service assumption. A path may start before its first selected pickup. Intermediate unselected nodes confer no access.

Prefilter demand by straight-line lower bound, then route over the pedestrian network with connectors using the Stage 3 snap limits of 75 m for origins and 45 m for stops and gates. Each sparse matrix row records a walk of at most 400 m. All alternatives serving a site use the same boarding node and have independently qualifying transfers. Candidate status describes desktop plausibility only. No site has field-verified boarding eligibility.

## Model and cross-checks

Adapt Church and ReVelle (1974), *The maximal covering location problem*. Binary x selects boarding sites, y credits covered cells, and z activates an inbound path. For budget b in {0,1,2,3}, maximize Σ Pᵢ yᵢ subject to

- Σ xⱼ ≤ b and Σ zᵣ ≤ 1.
- xⱼ ≤ Σ zᵣ over paths containing node j.
- yᵢ ≤ Σ xⱼ over sites with an eligible walk from i.

The one-path rule enforces joint service. SciPy milp uses HiGHS with zero target relative gap. Reject nonoptimal solver status. Enumerate all subsets allowed by each path and compare the unique population union against the solver within 0.00001 resident. Among tied solutions prefer fewer sites, shorter paths and lexical site IDs. Route ID breaks equal-length ties. The heuristic considers descending standalone population then ascending ID, accepting only positive gains compatible with one path and the same budget.

The independent test recomputes all site walks using full-graph SciPy Dijkstra without a radial prefilter, checks the source road arcs, verifies baseline eligibility and evaluates combinations again from the candidate side. Two toy cases in the solver script test overlap and incompatible alternatives. The GIS selection layers show budget three. The CSV outputs preserve every budget, runtime, route sequence, eligibility and contribution. Rebuild maps and update their narrative labels if changing the reference scenario.
