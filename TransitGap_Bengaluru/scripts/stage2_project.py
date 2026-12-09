"""Create editable layer groups and export five QGIS print layouts."""
import os
import zipfile
from pathlib import Path
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from qgis.core import *
from qgis.PyQt.QtGui import QColor, QFont

app = QgsApplication([], False)
app.initQgis()
QgsSettings().setValue("qgis/enableWALForSQLite3", False)
p = QgsProject.instance()
crs = QgsCoordinateReferenceSystem("EPSG:32643")
p.setCrs(crs)
p.setFilePathStorage(Qgis.FilePathType.Relative)
project_path = Path("qgis/TransitGap_Bengaluru.qgz").resolve()
db = Path("data/processed/TransitGap.gpkg").resolve()
p.setFileName(str(project_path))
root = p.layerTreeRoot()
groups = [root.addGroup(f"{i:02d} {name}") for i,name in enumerate([
    "Study Area","Administrative Boundaries","BMTC Network","Namma Metro Network",
    "Pedestrian and Road Networks","Population Data","Accessibility Analysis",
    "Population and Transit Gaps","Feeder Optimization","Validation and Scenarios"])]
layers = {}
def add(group, key, name, color=None, width=.25, show=False, subset=None):
    if key == "raster":
        l = QgsRasterLayer(str(Path("data/processed/worldpop_2025_native.tif").resolve()), name)
    else:
        l = QgsVectorLayer(f"{db}|layername={key}", name, "ogr")
    assert l.isValid(), key
    if subset:
        assert l.setSubsetString(subset)
    if color:
        symbol = l.renderer().symbol()
        if l.geometryType() == Qgis.GeometryType.Polygon:
            symbol.symbolLayer(0).setStrokeColor(QColor(color))
            symbol.symbolLayer(0).setStrokeWidth(width)
            symbol.symbolLayer(0).setFillColor(QColor("transparent"))
        else:
            symbol.setColor(QColor(color))
            if l.geometryType()==Qgis.GeometryType.Point:
                symbol.setSize(width)
                symbol.symbolLayer(0).setStrokeWidth(0)
            else:
                symbol.setWidth(width)
    p.addMapLayer(l,False)
    groups[group].addLayer(l).setItemVisibilityChecked(show)
    metadata=l.metadata()
    metadata.setTitle(name)
    metadata.setAbstract(["GBA 2025 via Bengaluru Votes","GBA 2025 via Bengaluru Votes",
                           "Unofficial Vonter BMTC GTFS, December 2026",
                           "Unofficial Vonter BMRCL GTFS and OpenStreetMap, December 2026",
                           "© OpenStreetMap contributors via BBBike. ODbL 1.0",
                           "WorldPop 2025 India constrained R2025A v1"][min(group,5)])
    l.setMetadata(metadata)
    layers[key]=l
    return l
add(0,"study_area","GBA study area","#223c55",.5,True)
add(0,"analysis_buffer","2 km analysis buffer","#6c899c",.25)
add(1,"wards","GBA wards","#92a4b0",.13,True)
corp=add(1,"corporations","Five city corporations",show=True)
palette=dict(Central="#e9a867",East="#73b7a9",North="#85a9ce",South="#c6a6d1",West="#e5d27d")
corp.setRenderer(QgsCategorizedSymbolRenderer("corporation",[QgsRendererCategory(name,
    QgsFillSymbol.createSimple({"color":color,"outline_color":"#526677","outline_width":".25"}),name)
    for name,color in palette.items()]))
add(2,"bmtc_routes","BMTC route patterns","#589f97",.13,True,'"local_pattern" = 1 AND "geom_status" = \'gtfs_shape\'')
add(2,"bmtc_stops","BMTC stops in analysis buffer","#176c68",.65,True,'"in_buffer" = 1')
add(2,"bmtc_route_stop","Ordered stops by pattern")
add(2,"bmtc_trips","GTFS trips by pattern")
metro=add(3,"metro_lines","Operational metro corridors",show=True)
metro.setRenderer(QgsCategorizedSymbolRenderer("line_id",[
    QgsRendererCategory(key,QgsLineSymbol.createSimple({"line_color":color,"line_width":".8"}),key.title())
    for key,color in [("PURPLE","#782d91"),("GREEN","#21834b"),("YELLOW","#d59300"),("PINK","#c33273")]]))
add(3,"metro_stations","Metro stations","#1c2840",1.5,True)
add(3,"metro_entrances","Mapped metro entrances","#a13971",1)
add(4,"pedestrian_nodes","Pedestrian nodes","#7381a1",.65)
add(4,"pedestrian_edges","Pedestrian edges","#7989b0",.14)
add(4,"road_nodes","Road network nodes","#766679",.65)
add(4,"road_network","Road network segments","#8e7284",.16)
add(4,"network_controls","Crossings, barriers and traffic controls","#583d63",.8)
add(5,"population_demand_cells","Population-demand cells","#236c54",.1)
add(5,"population_ward_allocation","Population allocation by cell and ward")
raster=add(5,"raster","WorldPop 2025 • people per native cell")
colors=[(0,"#f8f2db"),(10,"#e6d794"),(50,"#f3b65d"),(100,"#e68248"),(250,"#ce493e"),(500,"#7f2440"),(2000,"#421736")]
fn=QgsColorRampShader(0,2000)
fn.setColorRampType(Qgis.ShaderInterpolationMethod.Linear)
fn.setColorRampItemList([QgsColorRampShader.ColorRampItem(val,QColor(c),str(val)) for val,c in colors])
shader=QgsRasterShader(0,2000)
shader.setRasterShaderFunction(fn)
raster.setRenderer(QgsSingleBandPseudoColorRenderer(raster.dataProvider(),1,shader))
order="metro_stations metro_entrances metro_lines bmtc_stops bmtc_routes network_controls pedestrian_nodes road_nodes pedestrian_edges road_network study_area wards population_demand_cells raster corporations analysis_buffer".split()
root.setCustomLayerOrder([layers[k] for k in order])
root.setHasCustomLayerOrder(True)
extent = QgsRectangle(layers["study_area"].extent())
extent.combineExtentWith(metro.extent())
extent.scale(1.11)
p.viewSettings().setDefaultViewExtent(QgsReferencedRectangle(extent,crs))
for group in groups:
    group.setExpanded(group in (groups[1],groups[2],groups[3]))
p.metadata().setTitle("TransitGap Bengaluru • GIS data integration")
metadata=p.metadata()
metadata.setTitle("TransitGap Bengaluru • GIS data integration")
metadata.setAbstract("December 2026 baseline. See docs/DATA_SOURCES.md for licences, acquisition dates and limitations.")
p.setMetadata(metadata)

navy=QColor("#183248")
def label(layout,x,y,w,h,content,size=12,bold=False):
    l=QgsLayoutItemLabel(layout)
    l.setText(content)
    l.setFont(QFont("DejaVu Sans",size,QFont.Bold if bold else QFont.Normal))
    l.setFontColor(navy)
    layout.addLayoutItem(l)
    l.attemptMove(QgsLayoutPoint(x,y))
    l.attemptResize(QgsLayoutSize(w,h))
    return l

specs=[
 ("01_study_area","Bengaluru study area","Five corporations • 369 wards","study_area wards corporations","corporations wards","GBA 2025 final geography via Bengaluru Votes"),
 ("02_bmtc","BMTC bus network","Stops in the 2 km buffer and GTFS route patterns","bmtc_stops bmtc_routes study_area wards","bmtc_stops bmtc_routes study_area","Vonter BMTC GTFS 2026-12-04 (unofficial) • GBA"),
 ("03_metro","Operational metro network","Four corridors • 88 unique stations","metro_stations metro_lines study_area wards","metro_stations metro_lines study_area","Vonter BMRCL GTFS 2026-12-05 (unofficial) • © OpenStreetMap contributors • GBA"),
 ("04_multimodal","Integrated transport network","BMTC stops and routes together with Namma Metro","metro_stations metro_lines bmtc_stops bmtc_routes study_area wards","metro_stations metro_lines bmtc_stops bmtc_routes","Vonter BMTC and BMRCL GTFS (unofficial) • © OpenStreetMap contributors • GBA"),
 ("05_population","WorldPop population distribution","2025 constrained estimates • people per native cell","study_area raster","raster study_area","WorldPop India 2025, R2025A v1 • GBA • blank cells include NoData")
]
for stem,title,subtitle,map_keys,legend_keys,credit in specs:
    layout=QgsPrintLayout(p)
    layout.initializeDefaults()
    layout.setName(title)
    layout.pageCollection().pages()[0].setPageSize("A4",QgsLayoutItemPage.Landscape)
    label(layout,9,3,270,12,title,23,True)
    label(layout,10,15,270,8,subtitle,11)
    m=QgsLayoutItemMap(layout)
    layout.addLayoutItem(m)
    m.attemptMove(QgsLayoutPoint(9,27))
    m.attemptResize(QgsLayoutSize(199,165))
    m.setCrs(crs)
    m.setLayers([layers[k] for k in map_keys.split()])
    m.setKeepLayerSet(True)
    m.zoomToExtent(extent)
    m.setFrameEnabled(True)
    m.setFrameStrokeColor(QColor("#aebdc5"))
    label(layout,214,29,70,13,"↑  GRID NORTH",12,True)
    if stem=="05_population":
        label(layout,213,45,78,12,"People per native cell",12,True)
        for i,(val,c) in enumerate(colors):
            square=QgsLayoutItemShape(layout)
            square.setSymbol(QgsFillSymbol.createSimple({"color":c,"outline_style":"no"}))
            layout.addLayoutItem(square)
            square.attemptMove(QgsLayoutPoint(215,61+i*10))
            square.attemptResize(QgsLayoutSize(5,5))
            label(layout,223,59+i*10,60,8,f"{val:,}",10)
        label(layout,214,132,77,10,"GBA outline shown in blue",9)
    else:
        legend=QgsLayoutItemLegend(layout)
        legend.setTitle("Map layers")
        legend.setLinkedMap(m)
        legend.setAutoUpdateModel(False)
        legend.model().rootGroup().removeAllChildren()
        for key in legend_keys.split():
            legend.model().rootGroup().addLayer(layers[key])
        layout.addLayoutItem(legend)
        legend.attemptMove(QgsLayoutPoint(213,47))
        legend.adjustBoxSize()
    bar=QgsLayoutItemScaleBar(layout)
    bar.setStyle("Single Box")
    bar.setLinkedMap(m)
    bar.applyDefaultSize()
    bar.setUnits(Qgis.DistanceUnit.Kilometers)
    bar.setUnitsPerSegment(2)
    bar.setNumberOfSegmentsLeft(0)
    bar.setNumberOfSegments(2)
    bar.setUnitLabel("km")
    layout.addLayoutItem(bar)
    bar.attemptMove(QgsLayoutPoint(214,172))
    label(layout,9,193,280,10,"Sources • "+credit+"   |   EPSG:32643",9)
    p.layoutManager().addLayout(layout)
    exporter=QgsLayoutExporter(layout)
    settings=QgsLayoutExporter.ImageExportSettings()
    settings.dpi=300
    settings.generateWorldFile=False
    assert exporter.exportToImage(f"maps/{stem}.png",settings)==QgsLayoutExporter.Success
    pdf = QgsLayoutExporter.PdfExportSettings()
    pdf.rasterizeWholeImage = True
    pdf.dpi = 300
    assert exporter.exportToPdf(f"maps/{stem}.pdf",pdf)==QgsLayoutExporter.Success
assert p.write()
# Layout layer sets contain weak references that QGIS 3.40 serializes as absolute sources.
# Their layer IDs resolve independently. Normalize the fallback sources for relocation.
temp = project_path.with_suffix(".tmp")
with zipfile.ZipFile(project_path) as original, zipfile.ZipFile(temp, "w", zipfile.ZIP_DEFLATED) as updated:
    for member in original.namelist():
        contents = original.read(member)
        if member.endswith(".qgs"):
            contents = contents.replace(str(db.parent).encode(), b"../data/processed")
        updated.writestr(member, contents)
temp.replace(project_path)
print("QGIS project and five layouts exported")
