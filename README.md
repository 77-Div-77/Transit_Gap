# TransitGap Bengaluru

How many Bengaluru residents can reach Namma Metro on foot or by taking a BMTC bus? This QGIS and Python study combines WorldPop 2025 population counts, pedestrian routes and transit service data across **369 wards in five corporations**.

**Stages 1–5 are complete.** A proposed 4.97 km inbound feeder in Kundalahalli could reach 2,381 additional residents across three new stops. Field checks are still required.

[Stage 5 report](TransitGap_Bengaluru/docs/STAGE5_REPORT.md) · [Five maps](TransitGap_Bengaluru/maps/stage5/Stage5_Atlas.pdf) · [Budget comparison](TransitGap_Bengaluru/results/stage5/solutions.csv)

## What the analysis found

For the 9 December 2026 service snapshot, the model classified 6,048,447 residents with usable population estimates. Each resident counts once, including those with both metro options.

| Metro access | Estimated residents | Share |
|---|---:|---:|
| Direct walk or qualifying bus connection | 3,039,444 | 50.25% |
| Outside both options | 1,056,914 | 17.47% |
| Unresolved | 1,952,089 | 32.27% |

The unresolved group lacks enough evidence to classify access. Stage 5 excludes it from the confirmed gap. Percentages are rounded independently.

[Read the findings](TransitGap_Bengaluru/docs/STAGE4_REPORT.md) · [Compare wards](TransitGap_Bengaluru/results/tables/ward_statistics.csv) · [Compare corporations](TransitGap_Bengaluru/results/tables/corporation_statistics.csv) · [Explore station connectivity](TransitGap_Bengaluru/results/tables/metro_station_statistics.csv)

## Open the project

Extract the full **TransitGap_Stage5.zip** handover and open `TransitGap_Bengaluru/qgis/TransitGap_Stage5.qgz`. The ZIP includes the large spatial databases and both analytical atlases. A GitHub checkout alone needs the data restored or rebuilt.

See the [setup and validation guide](TransitGap_Bengaluru/README.md) for both workflows. The [original team project](GIS%20PROJECT/03_Master_QGIS) remains available separately.

## Follow the analysis

| Stage | Output |
|---|---|
| 1 · Source audit | [Input inventory and provenance](TransitGap_Bengaluru/docs/STAGE1_REPORT.md) |
| 2 · GIS preparation | [Cleaned layers and network preparation](TransitGap_Bengaluru/docs/STAGE2_REPORT.md) |
| 3 · Walking and transfers | [Pedestrian distances and route continuity](TransitGap_Bengaluru/docs/STAGE3_REPORT.md) |
| 4 · Accessibility and population | [Index assumptions and gap classification](TransitGap_Bengaluru/docs/STAGE4_METHODOLOGY.md) |
| 5 · Feeder optimization | [Kundalahalli model and checks](TransitGap_Bengaluru/docs/STAGE5_METHODOLOGY.md) |
| 6 · Sensitivity | Planned. Test walking and route constraints. |
