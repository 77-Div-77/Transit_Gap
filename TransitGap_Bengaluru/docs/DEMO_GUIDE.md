# TransitGap Bengaluru | Two-minute demonstration

Extract the ZIP first. Open **demo/TransitGap.html** in a desktop browser. From GitHub, download and extract **demo/TransitGap_offline.zip** first. No installation, server, login or internet connection is required. Set browser zoom to 100% and use full screen. The four buttons change the geography and statistics together.

![Interactive city view in an offline browser](demo_overview.png)

| Time | Action | What to say |
|---|---|---|
| 0:00–0:20 | City overview → Estimated population. Enable Bus routes and Bus stops. Select a purple station. | We studied 369 wards across five corporations. A nearby bus only qualifies for metro access if the route and transfer work. |
| 0:20–0:40 | Hide the two bus layers. Choose Underserved share. Select the dark outlined ward in East. | Kundalahalli has about 23,737 residents outside confirmed metro access. Unresolved households are counted separately. |
| 0:40–1:00 | Baseline → Candidates. Select a gold point. | The pilot begins at 22.69% coverage. Thirty-six sites passed desktop screening. Each dot represents a location, not one person. |
| 1:00–1:20 | Heuristic. Select a dark stop and compare individual and exclusive benefits. | Ranking sites by standalone reach adds 2,045 residents. Some catchments overlap. |
| 1:20–1:45 | Optimized. Select C0448 at the southern end. | The 4.97 km feeder adds 2,381 residents. That is 336 more than the heuristic. Coverage reaches 27.86%, up 5.18 percentage points. |
| 1:45–2:00 | Point to the red cells. Switch back to Baseline if needed. | About 21,356 people remain underserved. This is potential access. Boarding conditions, legal turns and the return route still need field checks. |

## Inspect the editable project

Open **qgis/TransitGap_Bengaluru.qgz** with the extracted data folder in place. Use QGIS 3.40 or later. In the Layers panel use Manage Map Themes (eye icon). Select a project bookmark from View → Panels → Spatial Bookmarks. Themes change visibility. Bookmarks change extent.

- **Greater Bengaluru** works with 00 Overview, 01 Integrated transport, 02 Bus walks, 03 Ward access and 04 Transit gaps.
- **Kundalahalli pilot** works with 05 Candidates, 06 Baseline, 07 Heuristic, 08 Optimized and 09 Field sample. Use the same bookmark for all three scenarios.
- Use Identify Features in top-down mode to inspect ward metrics in group 08, the station transfer screen in 07, candidates in 09 or selected stops in 11 and 12. Enable map tips to see field descriptions. The access-by-demand-cell layers carry the Stage 6 baseline and gain flags.
- Project → Layout Manager lists twelve editable layouts. Open the desired sheet and export PNG at 300 dpi or PDF. Map frames have fixed layer lists. Recheck manual legend swatches if editing any classification.

## Capture two genuine QGIS Desktop screenshots

These screenshots are pending. The build host rendered QGIS layouts but could not open QGIS Desktop. Do not label exported maps or the browser image as screenshots of QGIS.

Maximize QGIS at 1920 × 1080 or higher. Keep the Layers panel, toolbars and EPSG:32643 status bar visible. Hide personal paths and other application windows. Close notification bars.

1. Choose the Greater Bengaluru bookmark and 01 Integrated transport. Expand groups 01, 02 and 03. Show Corporation outlines, BMTC stop connectivity, BMTC route patterns, Metro stations and Operational metro corridors. Leave the buffered source stop layer visible in the tree but unchecked. Capture the whole application as **presentation/01_qgis_data_integration.png**.
2. Keep the Greater Bengaluru bookmark and choose 02 Bus walks. Expand group 06. Show Bus access • 400 m network walk and Corporation outlines. Expand the network layer legend so the three classes are legible. The adjacent straight-line and dissolved radius layers allow comparison. Save **presentation/02_qgis_accessibility_analysis.png**.
3. Optional automation for the first two views. In Plugins → Python Console run the command below, close the console within four seconds and wait for both renders. This helper captures the real window, replaces the two named PNGs and changes visibility. Inspect both images before using them. The helper could not be tested in Desktop here.

```python
from pathlib import Path
exec((Path(QgsProject.instance().fileName()).parent.parent/'scripts'/'capture_stage7.py').read_text(encoding='utf-8'))
```

For optional screenshots use 03 Ward access at city extent and 08 Optimized at pilot extent. Use the analytical exports for presentation assets 03–05.

## Fallback

If QGIS fails, open the local HTML. If the browser fails, use PNG maps 02, 04, 07, 09, 10 and 11 in maps/final, or the same pages of the final PDF atlas. Page 12 locates the 14 pending field samples. All are local files. If QGIS asks to repair paths, re-extract the whole project and keep qgis and data beside one another.

On Windows, use Win+Shift+S in window mode. In presentation/final/TransitGap_Bengaluru.pptx, select the map on slide 6 and use Picture Format → Change Picture → From a File → presentation/01_qgis_data_integration.png. Repeat on slide 7 with presentation/02_qgis_accessibility_analysis.png. Update the export labels to “QGIS Desktop” only after replacement. Save a copy and export a fresh PDF.
