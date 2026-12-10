# TransitGap Bengaluru

How many residents can reach Namma Metro on foot or by bus? This study combines pedestrian routes, transit connections and population estimates across 369 wards in five corporations.

[Offline map ZIP](demo/TransitGap_offline.zip) · [Demo guide](docs/DEMO_GUIDE.md) · [Technical report](docs/FINAL_REPORT.md) · [Final results](results/final_results.csv) · [Speaker notes](presentation/SPEAKER_NOTES.md)

## Start here

**For the demo**, extract the offline ZIP and open TransitGap.html in a browser. Switch between Baseline, Heuristic and Optimized.

**For QGIS**, extract the separately supplied Stage 9 handover, TransitGap_Bengaluru_Final.zip. Open `qgis/TransitGap_Bengaluru.qgz` inside its project folder. Keep the data folder beside qgis. GitHub omits the large analysis databases.

**For development**, run commands from the repository root. See [Reproduction](docs/REPRODUCIBILITY.md) and the [stage guide](docs/STAGE_GUIDE.md). Earlier handovers put the slide sources inside an extra final folder under presentation.

## Repository guide

| Folder | Contents |
|---|---|
| [docs](docs) | Reports, methods, field plan and viva preparation |
| [presentation](presentation) | Slide content, speaker notes and Gamma prompts |
| [demo](demo) | Interactive map |
| [qgis](qgis) | Editable QGIS projects and styles |
| [maps](maps) | Previews and PDF atlases |
| [results](results) | Ward statistics, scenarios and validation |
| [data](data) | Source inventory, licences and metadata |
| [config](config) | Thresholds, weights and route limits |
| [scripts](scripts) | Processing, visualization and packaging |
| [src](src) | Shared network routing code |
| [tests](tests) | Stage checks and regression tests |
| [GIS PROJECT](GIS%20PROJECT) | Original team data and QGIS work |

## What the analysis found

For the 9 December 2026 service snapshot, the model classified 6,048,447 residents with usable population estimates. Each resident counts once, including those with both metro options.

| Metro access | Estimated residents | Share |
|---|---:|---:|
| Direct walk or qualifying bus connection | 3,039,444 | 50.25% |
| Outside both options | 1,056,914 | 17.47% |
| Unresolved | 1,952,089 | 32.27% |

The unresolved group lacks enough evidence to classify access. Stage 5 excludes it from the confirmed gap. Percentages are rounded independently.

[Read the findings](docs/STAGE4_REPORT.md) · [Compare wards](results/tables/ward_statistics.csv) · [Compare corporations](results/tables/corporation_statistics.csv) · [Explore station connectivity](results/tables/metro_station_statistics.csv)

The optimized pilot raises estimated metro access in Kundalahalli from 22.69% to 27.86%. The [submission audit](docs/STAGE9_REPORT.md) explains the return trip, 14 pending field visits and remaining uncertainty.

#| 8 · Handover | [Proposal traceability](docs/FINAL_TRACEABILITY.md) |
| 9 · Review | [Reference comparison](results/validation/comparison.csv) |
