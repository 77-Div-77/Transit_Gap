"""Append the accessibility layers and checked QGIS layout exports."""
import csv
import json
import os
from pathlib import Path
import zipfile

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from qgis.PyQt.QtGui import QColor, QFont
from qgis.core import (Qgis, QgsApplication, QgsCategorizedSymbolRenderer,
    QgsFeature, QgsFillSymbol, QgsGeometry, QgsLayoutExporter, QgsLayoutItemLabel,
    QgsLayoutItemMap, QgsLayoutItemPage, QgsLayoutItemScaleBar, QgsLayoutItemShape,
    QgsLayoutPoint, QgsLayoutSize, QgsMarkerSymbol, QgsPrintLayout, QgsProject,
    QgsRectangle, QgsRendererCategory, QgsSettings, QgsVectorFileWriter, QgsVectorLayer)

app = QgsApplication([], False)
app.initQgis()
QgsSettings().setValue("qgis/enableWALForSQLite3", False)
root_path = Path.cwd()
project_path = root_path / "qgis/TransitGap_Bengaluru.qgz"
db = root_path / "data/processed/TransitGap.gpkg"
p = QgsProject.instance()
assert p.read(str(project_path))
root = p.layerTreeRoot()
for name in ("06 Accessibility Analysis", "07 Population and Transit Gaps", "09 Validation and Scenarios"):
    group = root.findGroup(name)
    for node in list(group.findLayers()):
        p.removeMapLayer(node.layerId())
analysis = root.findGroup("06 Accessibility Analysis")
gaps = root.findGroup("07 Population and Transit Gaps")
validation = root.findGroup("09 Validation and Scenarios")
study = p.mapLayersByName("GBA study area")[0]
wards = p.mapLayersByName("GBA wards")[0]
crs = p.crs()
cfg = json.loads(Path("config/project.json").read_text())
bt, mt = cfg["bus_m"], cfg["metro_m"]
title_case = {
    "bus": "BMTC stops",
    "metro": "Metro entrances",
    "linked": "Metro-serving BMTC stops",
}

# Standard dissolved straight-line buffers supplement the representative-cell comparison.
city = next(study.getFeatures()).geometry()
buffers = {}
for key, original, filter_value, threshold in (
    ("bus", "stage3_stop_connectivity", None, bt),
    ("metro", "metro_entrances", None, mt),
    ("linked", "stage3_stop_connectivity", "linked = 1", bt),
):
    layer = QgsVectorLayer(f"{db}|layername={original}", key, "ogr")
    assert layer.isValid()
    if filter_value:
        assert layer.setSubsetString(filter_value)
    buffered = [f.geometry().buffer(threshold, 24) for f in layer.getFeatures()]
    polygon = QgsGeometry.unaryUnion(buffered).intersection(city)
    assert not polygon.isEmpty() and polygon.isGeosValid(), key
    buffers[key] = polygon.area()/1e6
    memory = QgsVectorLayer("MultiPolygon?crs=EPSG:32643", key, "memory")
    feature = QgsFeature()
    polygon.convertToMultiType()
    feature.setGeometry(polygon)
    assert memory.dataProvider().addFeatures([feature])[0]
    options = QgsVectorFileWriter.SaveVectorOptions()
    options.driverName = "GPKG"
    options.layerName = "stage3_buffer_" + key
    options.actionOnExistingFile = QgsVectorFileWriter.CreateOrOverwriteLayer
    result = QgsVectorFileWriter.writeAsVectorFormatV3(memory, str(db), p.transformContext(), options)
    assert result[0] == QgsVectorFileWriter.NoError, result
with open("results/tables/stage3_dissolved_buffer_area.csv", "w") as file:
    writer = csv.writer(file)
    writer.writerow(["mode", "threshold_m", "clipped_union_area_km2", "segments_per_quadrant"])
    for key, area in buffers.items():
        writer.writerow([key, mt if key == "metro" else bt, area, 24])

access = {
    1: ("#167f78", "Walkable on modelled network"),
    2: ("#f4ad58", "Within radius, path exceeds limit"),
    3: ("#896cb1", "Network access unresolved"),
    4: ("#e5e9ed", "Outside radius"),
}
combined = {
    1: ("#167f78", "Direct walk or qualifying bus"),
    0: ("#d86e58", "Outside screened coverage"),
    -1: ("#896cb1", "Unresolved"),
}
station_status = {
    "multiple_supported_routes": ("#167f78","2+ supported bus routes"),
    "one_supported_route": ("#d88e40","1 supported bus route"),
    "no_supported_route": ("#c44b50","0 supported routes"),
    "unresolved": ("#896cb1","Transfer unresolved"),
    "proxy_only": ("#6c7885","Station point only"),
}

def add(table, name, parent, display=False):
    layer = QgsVectorLayer(f"{db}|layername={table}", name, "ogr")
    assert layer.isValid(), table
    p.addMapLayer(layer, False)
    parent.addLayer(layer).setItemVisibilityChecked(display)
    return layer


def categorize(layer, expression, palette, points=False):
    categories = []
    for key, (color, label) in palette.items():
        symbol = (QgsMarkerSymbol.createSimple({"color":color,"outline_color":"#ffffff","outline_width":".15","size":"2.2"})
                  if points else QgsFillSymbol.createSimple({"color":color, "outline_style":"no"}))
        categories.append(QgsRendererCategory(key, symbol, label))
    layer.setRenderer(QgsCategorizedSymbolRenderer(expression, categories))

map_specs = []
for key in title_case:
    limit = mt if key == "metro" else bt
    expr = (f'CASE WHEN "{key}_status" = 1 THEN 1 WHEN "{key}_straight_m" <= {limit} '
            f'AND "{key}_status" = 0 THEN 2 WHEN "{key}_status" = -1 THEN 3 ELSE 4 END')
    layer = add("stage3_demand_access", f"{title_case[key]} • {limit} m comparison", analysis)
    categorize(layer, expr, access)
    buffer = add("stage3_buffer_" + key, f"{title_case[key]} • dissolved radius", analysis)
    buffer.renderer().setSymbol(QgsFillSymbol.createSimple({"color":"#70ad9d80","outline_color":"#167f78","outline_width":".15"}))
    stem = {"bus": "06_bus_access", "metro": "07_metro_access", "linked":"08_bus_assisted_access"}[key]
    map_specs.append((stem, layer.name(), "Euclidean radius versus directed walking distance at WorldPop cell representatives", layer, access))
city_access = add("stage3_demand_access", "Combined access to metro", analysis)
categorize(city_access, "combined_status", combined)
map_specs.append(("09_combined_access", city_access.name(),
                  "Unique cells with a direct walk or an ordered BMTC ride to a mapped metro entrance", city_access, combined))
station_layer = add("stage3_stations","Metro station transfer screen", analysis)
categorize(station_layer, "station_status", station_status, points=True)
map_specs.append(("10_station_transfers", station_layer.name(),
                  f"Bus alighting point to metro entrance within {cfg['transfer_m']} m by walking network", station_layer, station_status))

ward = add("stage3_wards", "Ward population and access", gaps)
add("stage3_stop_connectivity", "BMTC stop connectivity", analysis)
add("stage3_route_witnesses", "Ordered route evidence", validation)
add("stage3_transfers", "Entrance-to-stop transfer checks", validation)
add("stage3_coverage", "Coverage and method disagreement", validation)
index = add("stage3_demand_access", "Multimodal index (0 to 1)", analysis)
index_colors = {
    0: ("#e3e6e9","Unresolved index"),
    1: ("#ede5bd","0 to <0.25"),
    2: ("#b7c88f","0.25 to <0.50"),
    3: ("#64aa95","0.50 to <0.75"),
    4: ("#167274","0.75 to 1"),
}
categorize(index, 'CASE WHEN "index_score" IS NULL THEN 0 WHEN "index_score" < 0.25 THEN 1 '
                  'WHEN "index_score" < 0.50 THEN 2 WHEN "index_score" < 0.75 THEN 3 ELSE 4 END', index_colors)
map_specs.append(("11_multimodal_index", index.name(),
                  "Walking access, scheduled service presence and transfer convenience", index, index_colors))

added = [x.layer() for x in analysis.findLayers()] + [ward]
root.setCustomLayerOrder(added + [x for x in root.customLayerOrder() if x not in added])
navy = QColor("#193248")

def label(layout, x, y, w, h, text, size, bold=False):
    item = QgsLayoutItemLabel(layout)
    item.setText(text)
    item.setFont(QFont("DejaVu Sans", size, QFont.Bold if bold else QFont.Normal))
    item.setFontColor(navy)
    layout.addLayoutItem(item)
    item.attemptMove(QgsLayoutPoint(x,y))
    item.attemptResize(QgsLayoutSize(w,h))

for stem, title, subtitle, layer, palette in map_specs:
    last = p.layoutManager().layoutByName(title)
    if last:
        p.layoutManager().removeLayout(last)
    layout = QgsPrintLayout(p)
    layout.initializeDefaults()
    layout.setName(title)
    layout.pageCollection().pages()[0].setPageSize("A4", QgsLayoutItemPage.Landscape)
    label(layout,9,4,278,12,title,22,True)
    label(layout,9,16,278,8,subtitle,10)
    viewport = QgsLayoutItemMap(layout)
    layout.addLayoutItem(viewport)
    viewport.attemptMove(QgsLayoutPoint(9,28))
    viewport.attemptResize(QgsLayoutSize(199,157))
    viewport.setCrs(crs)
    if layer == station_layer:
        metro = p.mapLayersByName("Operational metro corridors")[0]
        viewport.setLayers([layer, metro, study, wards])
    else:
        viewport.setLayers([study, wards, layer])
    viewport.setKeepLayerSet(True)
    extent = QgsRectangle(study.extent())
    if layer == station_layer:
        extent.combineExtentWith(layer.extent())
    extent.scale(1.08)
    viewport.zoomToExtent(extent)
    viewport.setFrameEnabled(True)
    label(layout,214,30,77,9,"↑  GRID NORTH",10,True)
    label(layout,214,47,78,11,"Coverage classes" if layer != station_layer else "Station screen",11,True)
    for i, (color, legend) in enumerate(palette.values()):
        y = 62+i*13
        swatch = QgsLayoutItemShape(layout)
        swatch.setSymbol(QgsFillSymbol.createSimple({"color":color,"outline_style":"no"}))
        layout.addLayoutItem(swatch)
        swatch.attemptMove(QgsLayoutPoint(215,y))
        swatch.attemptResize(QgsLayoutSize(4,4))
        label(layout,221,y-2,73,11,legend,9)
    scale = QgsLayoutItemScaleBar(layout)
    scale.setStyle("Single Box")
    scale.setLinkedMap(viewport)
    scale.applyDefaultSize()
    scale.setUnits(Qgis.DistanceUnit.Kilometers)
    scale.setUnitsPerSegment(2)
    scale.setNumberOfSegmentsLeft(0)
    scale.setNumberOfSegments(2)
    scale.setUnitLabel("km")
    layout.addLayoutItem(scale)
    scale.attemptMove(QgsLayoutPoint(214,169))
    label(layout,9,190,280,8,"Sources • GBA wards, Vonter GTFS, © OpenStreetMap contributors, WorldPop 2025 • EPSG:32643",9)
    p.layoutManager().addLayout(layout)
    exporter = QgsLayoutExporter(layout)
    png = QgsLayoutExporter.ImageExportSettings()
    png.dpi = 220
    pdf = QgsLayoutExporter.PdfExportSettings()
    pdf.dpi = 220
    pdf.rasterizeWholeImage = True
    assert exporter.exportToImage(f"maps/{stem}.png",png) == QgsLayoutExporter.Success
    assert exporter.exportToPdf(f"maps/{stem}.pdf",pdf) == QgsLayoutExporter.Success
assert p.write()
temporary = project_path.with_suffix(".tmp")
with zipfile.ZipFile(project_path) as original, zipfile.ZipFile(temporary, "w", zipfile.ZIP_DEFLATED) as updated:
    for info in original.infolist():
        content = original.read(info)
        if info.filename.endswith(".qgs"):
            content = content.replace(str(db.parent).encode(), b"../data/processed")
        updated.writestr(info, content)
temporary.replace(project_path)
print("Stage 3 layers, dissolved buffers and six QGIS layouts exported")
