"""Extend the Stage 3 project with editable Stage 4 maps and export each layout."""
import csv
import os
from pathlib import Path
import zipfile

os.environ.setdefault("QT_QPA_PLATFORM","offscreen")
from qgis.PyQt.QtGui import QColor, QFont
from qgis.core import (Qgis, QgsApplication, QgsCategorizedSymbolRenderer, QgsFillSymbol,
    QgsLayoutExporter, QgsLayoutItemLabel, QgsLayoutItemMap, QgsLayoutItemPage,
    QgsLayoutItemScaleBar, QgsLayoutItemShape, QgsLayoutPoint, QgsLayoutSize,
    QgsLineSymbol, QgsMarkerSymbol, QgsPrintLayout, QgsProject, QgsRectangle,
    QgsRendererCategory, QgsSettings, QgsVectorLayer)

app = QgsApplication([], False)
app.initQgis()
QgsSettings().setValue("qgis/enableWALForSQLite3", False)
project = QgsProject.instance()
assert project.read(str(Path("qgis/TransitGap_Bengaluru.qgz").absolute()))
project.setFilePathStorage(Qgis.FilePathType.Relative)
path = Path("qgis/TransitGap_Stage4.qgz").absolute()
project.setFileName(str(path))
db = Path("data/processed/Stage4.gpkg").absolute()
root = project.layerTreeRoot()
for node in root.findLayers():
    node.setItemVisibilityChecked(False)
group = root.insertGroup(0, "Stage 4 • Population and transit gaps")
outline = project.mapLayersByName("GBA study area")[0]
corp = project.mapLayersByName("Five city corporations")[0].clone()
corp.setName("Corporation outlines")
corp.setRenderer(outline.renderer().clone())
corp.renderer().symbol().symbolLayer(0).setStrokeWidth(.26)
project.addMapLayer(corp,False)
group.addLayer(corp)
transit = project.mapLayersByName("Operational metro corridors")[0].clone()
transit.setName("Metro corridors • context")
from qgis.core import QgsSingleSymbolRenderer
transit.setRenderer(QgsSingleSymbolRenderer(QgsLineSymbol.createSimple({"color":"#8c9fab","width":".5"})))
project.addMapLayer(transit,False)
group.addLayer(transit).setItemVisibilityChecked(False)
out = Path("maps/stage4")
out.mkdir(parents=True,exist_ok=True)
with open("results/tables/city_statistics.csv") as f:
    city = next(csv.DictReader(f))
with open("results/tables/metro_station_statistics.csv") as f:
    stations = list(csv.DictReader(f))
with open("results/tables/ward_statistics.csv") as f:
    wards = list(csv.DictReader(f))
teal = ["#edf3e5","#c8e2cf","#86c8b5","#359e91","#005d5c"]
red = ["#fff1da","#fbd299","#f3a366","#d96546","#9c2938"]
blue = ["#edf2f8","#c8dcef","#8cbad8","#4387b6","#1b4f79"]
grey = "#c4c5cd"
navy = "#173047"
layers = []


def add(table, name, show=False):
    layer = QgsVectorLayer(f"{db}|layername={table}", name, "ogr")
    assert layer.isValid(), table
    project.addMapLayer(layer,False)
    group.addLayer(layer).setItemVisibilityChecked(show)
    layers.append(layer)
    return layer


def style(layer, field, limits, palette, names):
    expression = f'CASE WHEN "{field}" IS NULL THEN -1 '
    for i, threshold in enumerate(limits):
        expression += f'WHEN "{field}" < {threshold} THEN {i} '
    expression += f"ELSE {len(limits)} END"
    classes = []
    for i,(color, name) in enumerate(zip(palette,names)):
        border = "no" if field=="A" else "solid"
        symbol = QgsFillSymbol.createSimple({"color":color,"outline_style":border,
                                            "outline_color":"#ffffff","outline_width":".065"})
        classes.append(QgsRendererCategory(i,symbol,name))
    null_symbol = QgsFillSymbol.createSimple({"color":grey,"outline_style":"no"})
    classes.append(QgsRendererCategory(-1,null_symbol,"Unresolved"))
    layer.setRenderer(QgsCategorizedSymbolRenderer(expression,classes))


def label(layout,x,y,w,h,content,size=10,bold=False,color=navy):
    item = QgsLayoutItemLabel(layout)
    item.setText(content)
    item.setFont(QFont("DejaVu Sans", size, QFont.Bold if bold else QFont.Normal))
    item.setFontColor(QColor(color))
    layout.addLayoutItem(item)
    item.attemptMove(QgsLayoutPoint(x,y))
    item.attemptResize(QgsLayoutSize(w,h))


def swatch(layout,x,y,color):
    block=QgsLayoutItemShape(layout)
    block.setSymbol(QgsFillSymbol.createSimple({"color":color,"outline_style":"no"}))
    layout.addLayoutItem(block)
    block.attemptMove(QgsLayoutPoint(x,y))
    block.attemptResize(QgsLayoutSize(5,5))


def draw(stem,title,subtitle,layer,legend,unit,stat,caption,station=False):
    layout = QgsPrintLayout(project)
    layout.initializeDefaults()
    layout.setName("Stage 4 • "+title)
    layout.pageCollection().pages()[0].setPageSize("A4",QgsLayoutItemPage.Landscape)
    label(layout,10,3,275,12,title,21,True)
    label(layout,10,16,280,8,subtitle,10)
    view=QgsLayoutItemMap(layout)
    layout.addLayoutItem(view)
    view.attemptMove(QgsLayoutPoint(10,28))
    view.attemptResize(QgsLayoutSize(190,158))
    view.setCrs(project.crs())
    view.setLayers([layer,transit,corp] if station else [corp,layer])
    view.setKeepLayerSet(True)
    extent=QgsRectangle(outline.extent())
    if station:
        extent.combineExtentWith(layer.extent())
    extent.scale(1.06)
    view.zoomToExtent(extent)
    view.setFrameEnabled(True)
    view.setFrameStrokeColor(QColor("#d5dfe5"))
    label(layout,209,29,82,9,unit,11,True)
    for i,(color,name) in enumerate(legend):
        y=44+i*10
        swatch(layout,210,y,color)
        label(layout,218,y-1.5,72,8,name,9)
    label(layout,209,111,82,16,stat,20,True,"#006b69")
    label(layout,209,128,83,30,caption,10)
    label(layout,209,158,80,8,"↑  GRID NORTH",9,True)
    scale=QgsLayoutItemScaleBar(layout)
    scale.setStyle("Single Box")
    scale.setLinkedMap(view)
    scale.applyDefaultSize()
    scale.setUnits(Qgis.DistanceUnit.Kilometers)
    scale.setUnitsPerSegment(2)
    scale.setNumberOfSegmentsLeft(0)
    scale.setNumberOfSegments(2)
    scale.setUnitLabel("km")
    layout.addLayoutItem(scale)
    scale.attemptMove(QgsLayoutPoint(209,172))
    label(layout,10,189,280,7,"TransitGap Bengaluru   /   9 Dec 2026   /   EPSG:32643   /   GBA wards, WorldPop 2025, Vonter GTFS, © OpenStreetMap contributors",8)
    label(layout,10,196,280,7,"Thin lines divide wards where shown. Dark outlines mark corporations. Population figures are modelled estimates.",8)
    project.layoutManager().addLayout(layout)
    exporter=QgsLayoutExporter(layout)
    png=QgsLayoutExporter.ImageExportSettings()
    png.dpi=300
    png.generateWorldFile=False
    pdf=QgsLayoutExporter.PdfExportSettings()
    pdf.dpi=300
    pdf.rasterizeWholeImage=True
    assert exporter.exportToImage(str(out/(stem+".png")),png)==QgsLayoutExporter.Success
    assert exporter.exportToPdf(str(out/(stem+".pdf")),pdf)==QgsLayoutExporter.Success
    print(stem,flush=True)


bands = ["0 to <0.2","0.2 to <0.4","0.4 to <0.6","0.6 to <0.8","0.8 to 1"]
scores = [0.2,0.4,0.6,0.8]
ward_table = "ward_accessibility_statistics"
specs = [
    ("01_composite","Multimodal access by demand cell","Equal weights for walking, structural service and transfer convenience. Grey cells have an unresolved score.",
     "demand_accessibility_index","A",scores,teal,bands,"Composite score",
     f"{float(city['weighted_A']):.3f}","Population-weighted mean\nacross scored residents."),
    ("02_population","Estimated population by ward","WorldPop 2025 counts split by each ward’s share of the source cell. Ward size varies across Bengaluru.",
     ward_table,"population",[10000,15000,20000,30000],blue,["Under 10,000","10,000 to <15,000","15,000 to <20,000","20,000 to <30,000","30,000 and above"],
     "Residents per ward",f"{float(city['population'])/1e6:.2f} million","Residents with available\npopulation estimates."),
    ("03_weighted","Population-weighted ward accessibility","Each ward mean uses residents with a resolved index. The score bands match the demand-cell map.",
     ward_table,"weighted_A",scores,teal,bands,"Weighted mean score",
     f"{float(city['scored_pct']):.1f}%","Share of the city population\nwith a resolved index."),
    ("04_gap_share","Share of residents underserved","People outside both qualifying metro options as a percentage of each ward’s known population.",
     ward_table,"underserved_pct",[5,15,30,50],red,["Under 5%","5 to <15%","15 to <30%","30 to <50%","50% and above"],
     "Underserved share",f"{float(city['underserved_pct']):.1f}%","Citywide underserved share.\nUnresolved access is counted\nseparately."),
    ("05_gap_count","Residents outside qualifying metro access","The same resident is counted once across direct and bus-assisted access. Unresolved demand is excluded from the gap.",
     ward_table,"underserved_pop",[500,2000,5000,10000],red,["Under 500","500 to <2,000","2,000 to <5,000","5,000 to <10,000","10,000 and above"],
     "Underserved residents",f"{float(city['underserved_pop']):,.0f}","Estimated residents in the\nStage 5 demand pool.")
]
for stem,title,subtitle,table,field,limits,palette,names,unit,stat,caption in specs:
    layer=add(table,title,field=="underserved_pct")
    style(layer,field,limits,palette,names)
    legend=list(zip(palette,names))
    if field=="A":
        legend.append((grey,"Unresolved score"))
    draw(stem,title,subtitle,layer,legend,unit,stat,caption)
station=add("weak_metro_connectivity","Station transfer screen")
cats=[]
legend=[]
for name,color,diameter in [("Stronger","#158879",1.8),("Watch","#e8aa45",2.5),("Weak","#b63746",3.4),("Insufficient data","#7865a3",3)]:
    symbol=QgsMarkerSymbol.createSimple({"color":color,"size":str(diameter),"outline_color":"white","outline_width":".18"})
    cats.append(QgsRendererCategory(name,symbol,name))
    legend.append((color,name))
station.setRenderer(QgsCategorizedSymbolRenderer("screen",cats))
draw("06_stations","Bus connections at metro stations","The screen considers transfer stops, distinct route IDs and the shortest modelled stop-to-gate walk.",
     station,legend+[("#8c9fab","Metro corridor")],"Structural screen",
     str(sum(r["screen"]=="Weak" for r in stations))+" stations","Meet at least two weakness\ncriteria. Purple stations need\nbetter connection evidence.",True)
add("corporation_accessibility_statistics","Corporation access and population")
gap=add("underserved_demand","Stage 5 • underserved demand points")
gap.renderer().setSymbol(QgsMarkerSymbol.createSimple({"color":"#af3b3f","size":".65","outline_style":"no"}))
add("demand_ward_allocation","Fractional cell and ward allocation")
root.setCustomLayerOrder([corp,station,gap]+[l for l in root.customLayerOrder() if l not in (corp,station,gap)])
root.setHasCustomLayerOrder(True)
project.setTitle("TransitGap Bengaluru • Stage 4")
assert project.write(str(path))
temp=path.with_suffix(".tmp")
with zipfile.ZipFile(path) as original, zipfile.ZipFile(temp,"w",zipfile.ZIP_DEFLATED) as new:
    for name in original.namelist():
        data=original.read(name)
        if name.endswith(".qgs"):
            data=data.replace(str(db.parent).encode(),b"../data/processed")
            assert b"/workspace/" not in data
        new.writestr(name,data)
temp.replace(path)
