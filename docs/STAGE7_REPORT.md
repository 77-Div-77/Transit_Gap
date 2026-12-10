# Stage 7 | Visualization handover

The final QGIS project uses the Stage 6 results and preserves earlier authoritative layers. It has 67 layer entries in 14 groups, 10 map themes, two project bookmarks and 12 editable layouts. The six additional views show two walking comparisons, three pilot scenarios and local roads. Several views share a source. Opening the project shows the five corporations. Analysis layers are read-only by default to protect the inputs. Styling and layouts remain editable.

## Delivery

- qgis/TransitGap_Bengaluru.qgz uses relative paths. The 15 QML files in qgis/styles use the publication script's layer indices. The QGZ embeds the layouts, labels and renderers.
- maps/final has paired PDF and PNG sheets, each 320 × 180 mm at 300 dpi (3,779 × 2,125 pixels). PDF map content is rasterized for consistent rendering. Edit the original QGIS layout to make changes.
- demo/TransitGap.html embeds Leaflet, CSS and the data. It uses no tile service. The project retains exact geometries. The web copy simplifies ward and corporation polygons by 15 m, rail by 10 m and pilot lines by 2 m. Transparent projected images show 8,264 local BMTC patterns and pilot roads. These images support visual comparison. Inspect individual patterns in QGIS. No personal field records are included.
- presentation contains three analytical slides and two explicitly labelled fallback map exports. Local QGIS Desktop capture is pending for the first two slots. See [the demonstration guide](DEMO_GUIDE.md). The browser image in the guide is a genuine browser capture.

## Interpretation

The reference network classifies 50.25% of measured city residents as served by direct or assisted metro access. For the 400 m bus test, straight-line coverage is 82.84% versus 51.51% by walking network. The latter includes connector distances. Unknown walks have a separate class. The equal-weight score is averaged only over complete observations. Fixed breaks follow the Stage 4 definitions. The gap map uses all measured residents as the denominator.

Kundalahalli has 46,005 estimated residents, including 11,831 with unresolved access. The heuristic reaches 27 additional cells (2,045 residents) and the optimized route reaches 37 (2,381 residents). Baseline, heuristic and optimized coverage are 22.69%, 27.13% and 27.86%. No field visits or operating approvals are implied. All 14 verification records remain unvisited.

## Verification

The project check verifies source paths, layer validity, categories, map scales, exports, source CSV agreement and selected stop IDs. The HTML was opened locally in Qt WebEngine with external network access unavailable. The browser test clicked the four views, changed all three ward metrics, toggled transport and candidate layers, opened selected-stop popups and compared unique cell weights with the scenario panel. It checked the rendered canvas and absence of external web requests. See results/stage7. The test script can be run in a local browser by inserting tests/stage7_web.js as an inline script before the closing body tag in a temporary HTML copy and reloading. The title reports PASS or FAIL.

For a rebuild from the complete Stage 6 inputs, use the tested Debian QGIS 3.40 environment plus python3-pil, libjs-leaflet and poppler-utils. Run bash scripts/run_stage7.sh from the project folder. This replaces the publication project and outputs. Stage 6 is the saved input, so the final project is not read as an intermediate. The packaged final maps supersede the older individual Stage 1–3 exports.
