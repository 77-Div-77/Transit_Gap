# TransitGap Bengaluru viva preparation

**Why this project?** A stop close to a home may have no usable pedestrian approach, useful direction or entrance transfer. We estimate where these barriers leave residents without qualifying metro access.

**Why QGIS?** It supports projected spatial joins, geometry review, print layouts and editable GeoPackage layers. Python performs repeatable graph, population and optimization calculations.

**Why EPSG:32643?** Bengaluru lies in UTM zone 43N. That projected CRS measures local lengths in metres. Geographic coordinates give longitude and latitude in degrees. Web display coordinates are transformed separately.

**Vector versus raster?** Vectors store specific points, lines and polygons such as stops, streets and wards. A raster stores a grid. Each WorldPop cell holds an estimated population count.

**What are buffering and dissolving?** A buffer gives the straight-line area within a distance. A dissolve removes overlapping boundaries so the same place is counted once.

**Why not rely on buffers?** A 400 m bus radius gives 82.84% measured coverage. A 400 m walk on the graph gives 51.51%. Barriers and street topology change who qualifies.

**What is the shortest-path algorithm?** Dijkstra propagates the smallest cumulative edge cost through nonnegative directed links. Reverse searches reuse destination distances for many origins. Include connectors and within-edge distance.

**Where can graph results fail?** Incomplete OSM paths, unmapped entrances, missing crossings, uncertain access tags and snap choices can all alter reachable distances. Seven stations lack mapped gates.

**What is zonal statistics here?** We sum cell counts split by ward intersection fraction. We keep the native grid and avoid nearest-neighbour reassignment of counts to a warped image.

**Count or density?** The native values estimate residents per cell. Density divides a count by area. A small ward can have high density but lower total population.

**How did you test population conservation?** Ward totals and corporation totals reconcile with independently clipped study-area counts. The reported tolerance for final aggregation is 0.001 resident.

**How do you avoid counting residents twice?** Union the qualifying options by cell. For a ward use its allocated population share. Direct metro and bus-assisted coverage can overlap.

**How does a bus pattern qualify?** An active boardable stop precedes a later alighting stop on the same directional pattern. Its shape projections follow travel order and the alighting point has a gate walk within 400 m.

**What is normalized?** W is a distance margin, S is a capped structural count scaled to one and T is a normalized transfer margin or direct access. Equal weights sum to one, keeping the index in [0,1].

**Is the index a probability?** It is a comparative score. The binary qualifying-access rule has separate thresholds. A threshold or weight change has a different interpretation.

**Why equal weights?** They set a reproducible reference without survey calibration. Four tested schemes gave correlations of 0.9864–0.9921 versus equal weighting for the three alternatives.

**How are ward means weighted?** Sum cell score times resident share, then divide by the population with complete scores. Coverage percentages instead divide by all measured residents.

**Why Kundalahalli instead of Sampigehalli?** We considered the twenty largest confirmed gaps with feasible connections in mind. Kundalahalli ranked highest under the screen incorporating score, road junctions and nearby qualifying station anchors.

**How did you generate sites?** Start at eligible road nodes and mapped stops, connect to pedestrian demand and screen by road access, spacing and a qualifying directed feeder path. Keep the rejection reason.

**What is maximal covering?** Choose facilities under a budget to maximize unique demand within reach. Here x selects stops, y credits each covered demand cell and z activates a feasible route.

**What does the coverage matrix mean?** Each nonzero entry says a pilot cell can reach a candidate on foot under the threshold. A route eligibility constraint ensures the sites can share an inbound path.

**How do you enforce route length?** Precompute directed road paths at or below 7.5 km and ratio 1.8 to endpoint separation. Select sites that lie on one active alternative.

**Why HiGHS and enumeration?** HiGHS solves the mixed-integer model. Independent enumeration over feasible subsets of up to three provides a cross-check. Optimality is conditional on the inputs and catalogue.

**How does the heuristic differ?** It ranks standalone reach and adds feasible candidates in that order. Overlap reduces its net gain to 2,045 residents. The optimizer reaches 2,381 under the same budget.

**What is the denominator?** All measured pilot residents, including about 11,831 unresolved. The model credits incremental access only to residents with a confirmed baseline gap.

**Explain 5.18 points versus 22.82%.** The coverage difference is 27.86% minus 22.69% with unrounded arithmetic. Dividing the gain by baseline coverage gives the relative increase.

**Did you validate distances in the field?** Ten samples were re-routed on the same graph. This checks implementation and rounding. Zero of 14 planned field visits are complete, so there is no independent distance MAE.

**Which assumptions most affect the result?** Walking thresholds can change selected stops. A 5 km route cap and 1.4 ratio still admit F548. Four weighting schemes retain Kundalahalli as the pilot.

**Could BMTC run it tomorrow?** The study checks one modelled inbound path. Review curb, crossings, vehicle turns, layover, scheduling, operating approvals and the return path before deployment.

**What is the practical recommendation?** Field-check both the two-stop and three-stop options. Two stops deliver 85.9% of the three-stop gain. The third adds about 336 residents and 535 m of road travel.

**Is the improvement observed ridership?** It estimates potential access from residence cells under model assumptions. Ridership needs observed uptake and service operations.

## Final review questions

**What drives unresolved access?** Possible service or transfer evidence overlaps 1.87 million unresolved residents. The exclusive first-match total for that trigger is 1.55 million. Wider snapping alone cannot validate a crossing.

**Why is 74.20% different from 50.25%?** It divides by classified residents only. The principal denominator includes all measured residents. The extreme upper bound is 82.53%.

**Why keep an inbound model?** F548 has a 6.42 km directed return but needs a reversal at C0448. MF-4A could loop through C0114, adding approximately 2.24 km at the closest tested attachment. Both need signed-turn and curb checks.

**Why discuss F156?** It reaches 85.9% of the best gain with two stops. A 4.5 km inbound cap selects it. The heuristic uses three stops on this same path and obtains the same unique gain.

**What changed after rebuilding?** At 300, 400 and 500 m there are 38, 36 and 34 plausible sites. The fixed and regenerated solutions agree within each threshold. Stops change between thresholds.
