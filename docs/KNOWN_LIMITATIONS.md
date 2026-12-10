# Limits and handover
1. Obtain an official final GIS export and compare ward codes, names and polygon differences before regulatory use. The gazettes verify counts only.
2. Cross-check station aliases, the seven proxy stations listed in results/validation/spatial.json and gate accessibility against dated BMRCL maps and field observations. Do not infer closure from missing gates.
3. Audit graph components, pedestrian restrictions, crossings, duplicates and snap distances before measuring walking access. Two legacy Kundalahalli CSVs disagree even on SAP Labs to BEML Layout Gate. One reports unreachable and one reports about 3,037 m.
4. Use the native population window and retain missingness. Establish any model-specific redistribution terms before publishing. The nine team rasters are preserved for comparison.
5. The original QGIS project was saved in 3.44.15. Six missing references are listed in spatial.json. Restore the original 01_Raw_Data folder to reproduce those layouts. The new project has independent links. A team repository URL with read access is needed to reconcile any later changes.

Stage 3 keeps missing nearby paths, unmatched points and station proxies visible. Perpendicular connectors, missing crossings, gated access, approximate raster-cell placement and unverified actual operations can affect the results. See STAGE3_REPORT.md.
