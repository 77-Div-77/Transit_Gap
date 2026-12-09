# TransitGap Bengaluru

## Stage 9 · Submission review

[Audit and field assignments](TransitGap_Bengaluru/docs/STAGE9_REPORT.md) · [Results](TransitGap_Bengaluru/docs/FINAL_REPORT.md) · [Demo](TransitGap_Bengaluru/docs/DEMO_GUIDE.md) · [Coverage audit](TransitGap_Bengaluru/results/validation/comparison.csv)

Use **TransitGap_Bengaluru_Final.zip** supplied separately with the Stage 9 handover. Extract it completely and open **qgis/TransitGap_Bengaluru.qgz** or **demo/TransitGap.html**. The repository and presentation kit omit the large databases. For the 69-layer project run the checks in the audit guide. Later sections describe historical releases.

The reference optimum reproduced at 27.86% pilot coverage. F548 totals 11.39 km including a modelled return. Both return options need a turnaround check. All 14 field observations, independent positional and walking validation, two Desktop screenshots and the official group number remain outstanding.

**Stage 8 · Final handover.** See the [technical report source](TransitGap_Bengaluru/docs/FINAL_REPORT.md), [reproduction guide](TransitGap_Bengaluru/docs/REPRODUCIBILITY.md) and [proposal audit](TransitGap_Bengaluru/docs/FINAL_TRACEABILITY.md). The submission ZIP includes the editable deck, PDF report and GIS data. Field visits and genuine QGIS Desktop captures remain pending.


How many Bengaluru residents can reach Namma Metro on foot or by taking a BMTC bus? This QGIS and Python study combines WorldPop 2025 population counts, pedestrian routes and transit service data across **369 wards in five corporations**.

**Stage 7 · Interactive demonstration and final QGIS maps.** In Kundalahalli, the three-stop proposal raises estimated metro access from 22.69% to 27.86%. Two stops deliver 85.9% of that gain. All 14 field checks remain outstanding.
[Offline demo ZIP](TransitGap_Bengaluru/demo/TransitGap_offline.zip) · [Two-minute guide](TransitGap_Bengaluru/docs/DEMO_GUIDE.md) · [Stage 7 report](TransitGap_Bengaluru/docs/STAGE7_REPORT.md)

Download the demo ZIP, extract it and open TransitGap.html in a browser. Select Baseline, Heuristic or Optimized to compare the same ward. The full handover contains 12 editable layouts, 10 themes and 67 layer entries. Two genuine QGIS Desktop screenshots remain to be captured locally.

[Stage 6 evaluation](TransitGap_Bengaluru/docs/STAGE6_REPORT.md) · [Scenario atlas](TransitGap_Bengaluru/maps/stage6/Stage6_Atlas.pdf) · [Field plan](TransitGap_Bengaluru/docs/validation_summary.md)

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

Extract the full **TransitGap_Stage7.zip** handover and open `TransitGap_Bengaluru/qgis/TransitGap_Bengaluru.qgz`. The ZIP includes the large spatial databases and all three analytical atlases. A GitHub checkout alone needs the data restored or rebuilt.

See the [setup and validation guide](TransitGap_Bengaluru/README.md) for both workflows. The [original team project](GIS%20PROJECT/03_Master_QGIS) remains available separately.

## Follow the analysis

| Stage | Output |
|---|---|
| 1 · Source audit | [Input inventory and provenance](TransitGap_Bengaluru/docs/STAGE1_REPORT.md) |
| 2 · GIS preparation | [Cleaned layers and network preparation](TransitGap_Bengaluru/docs/STAGE2_REPORT.md) |
| 3 · Walking and transfers | [Pedestrian distances and route continuity](TransitGap_Bengaluru/docs/STAGE3_REPORT.md) |
| 4 · Accessibility and population | [Index assumptions and gap classification](TransitGap_Bengaluru/docs/STAGE4_METHODOLOGY.md) |
| 5 · Feeder optimization | [Kundalahalli model and checks](TransitGap_Bengaluru/docs/STAGE5_METHODOLOGY.md) |
| 6 · Sensitivity | [12 walking scenarios, four weight schemes and 24 route settings](TransitGap_Bengaluru/results/stage6) |
| 7 · Visualization | [Offline demonstration and classroom walkthrough](TransitGap_Bengaluru/docs/DEMO_GUIDE.md) |
