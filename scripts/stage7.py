"""Publish a portable project from Stage 6 without changing source geometries."""
import os,zipfile,csv,json,shutil
from pathlib import Path
os.environ['QT_QPA_PLATFORM']='offscreen'
from qgis.core import *
from qgis.PyQt.QtGui import QColor,QFont
app=QgsApplication([],False)
app.initQgis()
QgsSettings().setValue('qgis/enableWALForSQLite3',False)
p=QgsProject.instance()
assert p.read(str(Path('qgis/TransitGap_Stage6.qgz').resolve()))
root=p.layerTreeRoot()
mgr=p.layoutManager()
for old in list(mgr.layouts()):mgr.removeLayout(old)
out=Path('maps/final')
for d in [out,Path('qgis/styles'),Path('presentation'),Path('results/stage7')]:d.mkdir(exist_ok=True,parents=True)
names=['Study Area','Administrative Boundaries','BMTC Transport Network','Operational Namma Metro','Pedestrian and Road Networks','WorldPop Population','Walking Accessibility','Multimodal Accessibility','Population and Transit Gaps','Pilot Area and Feeder Candidates','Baseline Scenario','Heuristic Scenario','Optimized Scenario','Validation and Field Samples']
groups=[[15,0],[13,12,16,7],[2,1,5,17,30],[24,27,18,28,23,10],[9,31,32,37,38],[43,34,33,14],[3,4,19,20,21,22,8,29],[25,35,26,41],[39,36,11,40,42],[45,56,52,53,44,46,55],[54,6,58],[48,47],[51,50,49,57],[59,60]]
# QGIS serializes map layers by ID. Check all identifiers before assigning styles.
L=sorted(p.mapLayers().values(),key=lambda l:l.id())
assert len(L)==61 and L[59].name()=='validation_samples' and L[35].name()=='Population-weighted ward accessibility'
assert sorted(sum(groups,[]))==list(range(61))
navy,teal,white,purple,amber,red,gray='#102D3D','#14877D','#F8FAFB','#7652A8','#D6A044','#C65A45','#959EAC'
greens=['#e7f4ef','#b6e3d5','#65beaa',teal,'#074d50']
reds=['#fceee5','#f6c7a8','#e89270',red,'#862f29']
blues=['#e8f1f6','#bfdce8','#80b4ce','#397f9e','#164768']
p.setBackgroundColor(QColor(white))
p.setTitle('TransitGap Bengaluru | Population and feeder access')
p.setFilePathStorage(Qgis.FilePathType.Relative)
root.setHasCustomLayerOrder(False)
for l in L:
    if hasattr(l,'setReadOnly'):l.setReadOnly(True)
for child in list(root.children()):root.takeChild(child)
tree=[]
for i,ids in enumerate(groups):
    group=root.addGroup(f'{i:02} '+names[i])
    group.setExpanded(i in (1,8))
    tree.append(group)
    for j in ids:
        node=group.addLayer(L[j])
        node.setExpanded(False)
        node.setItemVisibilityChecked(False)
def copy(i,group,title):
    l=L[i].clone()
    l.setName(title)
    p.addMapLayer(l,False)
    node=tree[group].addLayer(l)
    node.setExpanded(False)
    node.setItemVisibilityChecked(False)
    L.append(l)
copy(3,6,'Bus access • 400 m straight line')
copy(3,6,'Bus access • 400 m network walk')
for group,mode in [(10,'Existing'),(11,'Heuristic'),(12,'Optimized')]:copy(58,group,mode+' • access by demand cell')
copy(38,9,'Pilot streets • transport context')
L[66].setSubsetString("highway IN ('primary','secondary','tertiary','residential','trunk','unclassified')")
for j,l in enumerate(L):
    if 44<=j<=60:l.setName(l.name().replace('_',' ').capitalize())
    if not isinstance(l,QgsVectorLayer):continue
    fields=l.fields().names()
    for k,key in enumerate(fields):
        alias={'weighted_A':'Population-weighted accessibility (0–1)','combined_pct':'Qualifying metro access (%)','combined_unknown_pop':'Unresolved residents','individual':'Standalone population gain','exclusive':'Residents uniquely served','length_m':'Inbound path (m)','A':'Composite index (0–1)','nearest_confirmed_m':'Shortest transfer walk (m)','continuous_routes':'Distinct supported routes','screen':'Feeder connectivity','known_pop':'Measured population','connected_stops':'Transfer stops','W':'Walking score','S':'Service score','T':'Transfer score'}.get(key,key.replace('_',' ').capitalize())
        l.setFieldAlias(k,alias)
    for key in ['candidate','ward_name','station_name','sample_id','stop_name','corporation','cell_id']:
        if key in fields:
            l.setDisplayExpression('"'+key+'"')
            break
    keys=[k for k in ['ward_name','corporation','station_name','candidate','population','combined_pct','underserved_pop','weighted_A','combined_unknown_pop','screen','connected_stops','continuous_routes','nearest_confirmed_m','station','route','individual','exclusive','length_m','status','reason','sample_id','outcome'] if k in fields]
    if keys:l.setMapTipTemplate('<br>'.join(l.attributeDisplayName(l.fields().indexOf(k))+': [% "'+k+'" %]' for k in keys))
def fill(c,stroke='white',w=.07):
    return QgsFillSymbol.createSimple({'color':c,'outline_color':stroke,'outline_width':str(w),'outline_style':'solid' if w else 'no'})
def dot(c,size,stroke=.12):
    return QgsMarkerSymbol.createSimple({'color':c,'size':str(size),'outline_color':'white','outline_width':str(stroke),'outline_style':'solid' if stroke else 'no'})
def single(i,s):L[i].setRenderer(QgsSingleSymbolRenderer(s))
def line(i,c,w):single(i,QgsLineSymbol.createSimple({'color':c,'width':str(w)}))
def border(i,c,w):single(i,QgsFillSymbol.createSimple({'style':'no','outline_color':c,'outline_width':str(w)}))
def cats(i,expr,values,colors,labels,points=0):
    entries=[QgsRendererCategory(v,dot(c,points) if points else fill(c,w=0 if i in (25,61,62) else .065),t) for v,c,t in zip(values,colors,labels)]
    L[i].setRenderer(QgsCategorizedSymbolRenderer(expr,entries))
    return list(zip(colors,labels))
def bands(i,field,cuts,colors,labels):
    expr='CASE WHEN "'+field+'" IS NULL THEN -1 '+''.join(f'WHEN "{field}" < {x} THEN {j} ' for j,x in enumerate(cuts))+'ELSE 4 END'
    return cats(i,expr,[0,1,2,3,4,-1],colors+[gray],labels+['Unresolved'])
corp=['Central','East','North','South','West']
legend1=cats(13,'corporation',corp,[amber,purple,'#74b5ac','#4378a1',teal],corp)
border(12,navy,.26)
border(15,navy,.3)
border(52,navy,.55)
border(16,'#ffffff',.06)
line(1,'#82aaba',.105)
line(27,purple,.72)
line(50,amber,1.25)
line(47,teal,1.2)
line(60,purple,.65)
line(66,'#d3dfe3',.15)
line(44,'#7da8bf',.48)
for i,c,size in [(24,purple,1.8),(2,teal,.45),(45,teal,2.1),(56,gray,1.05),(51,navy,3.3),(48,navy,3.3),(54,red,1.15),(53,purple,3),(59,red,2.45),(49,teal,1.4),(57,red,1.25)]:
    single(i,dot(c,size,0 if i==2 else .13))
cap=['0 to <0.2','0.2 to <0.4','0.4 to <0.6','0.6 to <0.8','0.8 to 1']
for i,key in [(25,'A'),(35,'weighted_A')]:score=bands(i,key,[.2,.4,.6,.8],greens,cap)
population=bands(11,'population',[10000,15000,20000,30000],blues,['Under 10,000','10,000 to <15,000','15,000 to <20,000','20,000 to <30,000','30,000 or more'])
gap=bands(39,'underserved_pct',[5,15,30,50],reds,['Under 5%','5 to <15%','15 to <30%','30 to <50%','50% or more'])
station=cats(41,'screen',['Stronger','Watch','Weak','Insufficient data'],[teal,amber,red,gray],['Stronger','Watch','Weak','Insufficient data'],2.6)
for i,expr in [(61,'CASE WHEN "bus_straight_m" <= 400 THEN 1 ELSE 0 END'),(62,'bus_status')]:
    access=cats(i,expr,[1,0,-1],[teal,'#e1eaef',gray],['Within 400 m','Outside 400 m','Unresolved walk'])
for j,field in enumerate(['','heuristic','optimized']):
    expr='baseline' if not field else f'CASE WHEN "{field}" = 1 THEN 2 ELSE "baseline" END'
    scenario=cats(63+j,expr,[1,0,2,-1],['#5884a4',red,teal,gray],['Existing access','Remaining gap','New access','Unresolved'],1.65)
def labels(i,key,size):
    lab=QgsPalLayerSettings()
    lab.fieldName=key
    lab.placement=Qgis.LabelPlacement.OverPoint if i==13 else Qgis.LabelPlacement.OrderedPositionsAroundPoint
    fmt=QgsTextFormat()
    fmt.setFont(QFont('DejaVu Sans',10,QFont.Bold))
    fmt.setSize(size)
    fmt.setColor(QColor(navy))
    buf=QgsTextBufferSettings()
    buf.setEnabled(True)
    buf.setSize(.7)
    fmt.setBuffer(buf)
    lab.setFormat(fmt)
    lab.dist=1.6
    lab.displayAll=True
    L[i].setLabeling(QgsVectorLayerSimpleLabeling(lab))
    L[i].setLabelsEnabled(True)
for i,key,size in [(13,'corporation',11),(51,'candidate',9),(48,'candidate',9),(59,'sample_id',8),(53,'station',8)]:labels(i,key,size)
city=QgsRectangle(L[15].extent())
city.combineExtentWith(L[24].extent())
city.scale(1.07)
pilot=QgsRectangle(L[52].extent())
for i in [50,47,60]:pilot.combineExtentWith(L[i].extent())
pilot.scale(1.15)
p.viewSettings().setDefaultViewExtent(QgsReferencedRectangle(city,p.crs()))
for title,extent in [('Greater Bengaluru',city),('Kundalahalli pilot',pilot)]:
    bm=QgsBookmark()
    bm.setName(title)
    bm.setExtent(QgsReferencedRectangle(extent,p.crs()))
    p.bookmarkManager().addBookmark(bm)
model=QgsLayerTreeModel(root)
order=[59,51,48,53,41,24,45,2,60,50,47,52,12,15,27,44,1,56,65,64,63,54,66,62,61,39,35,25,11,13]
root.setCustomLayerOrder([L[i] for i in order]+[l for j,l in enumerate(L) if j not in order])
root.setHasCustomLayerOrder(True)
def theme(name,ids):
    for i,l in enumerate(L):root.findLayer(l.id()).setItemVisibilityChecked(i in ids)
    p.mapThemeCollection().insert(name,QgsMapThemeCollection.createThemeFromCurrentState(root,model))
for title,ids in [('01 Integrated transport',[24,27,2,1,12]),('02 Bus walks',[12,62]),('03 Ward access',[12,35]),('04 Transit gaps',[52,12,39]),('05 Candidates',[45,52,66]),('06 Baseline',[52,63,66]),('07 Heuristic',[48,47,52,64,66]),('08 Optimized',[51,50,52,65,66]),('09 Field sample',[59,60,52,66]),('00 Overview',[13,15])]:theme(title,ids)
for i in [13,11,25,35,39,41,45,50,51,59,61,62,63,64,65]:
    L[i].saveNamedStyle(str(Path('qgis/styles')/f'{i:02}.qml'))
def item(obj,x,y,w,h):
    layout.addLayoutItem(obj)
    obj.attemptMove(QgsLayoutPoint(x,y))
    obj.attemptResize(QgsLayoutSize(w,h))
def text(x,y,w,h,msg,size=10,bold=False,color=navy):
    l=QgsLayoutItemLabel(layout)
    l.setText(msg)
    l.setFont(QFont('DejaVu Sans',size,QFont.Bold if bold else QFont.Normal))
    l.setFontColor(QColor(color))
    item(l,x,y,w,h)
def box(x,y,w,h,c):
    b=QgsLayoutItemShape(layout)
    b.setSymbol(fill(c,w=0))
    item(b,x,y,w,h)
def frame(x,y,w,h,ids,extent):
    m=QgsLayoutItemMap(layout)
    item(m,x,y,w,h)
    m.setCrs(p.crs())
    m.setLayers([L[i] for i in ids])
    m.setKeepLayerSet(True)
    m.setBackgroundEnabled(True)
    m.setBackgroundColor(QColor(white))
    m.zoomToExtent(extent)
    return m
def plate(n,title,subtitle,ids,legend,unit,stat,note,compare=None):
    global layout
    layout=QgsPrintLayout(p)
    layout.initializeDefaults()
    stem=f'{n:02}_'+title.replace(' ','_').replace('–','-').replace('?','')
    layout.setName(f'{n:02}  '+title)
    layout.pageCollection().pages()[0].setPageSize(QgsLayoutSize(320,180))
    box(0,0,320,2,teal)
    text(9,4,300,7,f'TRANSITGAP    /    BENGALURU                                        {"KUNDALAHALLI" if n>=9 else "GREATER BENGALURU"}     •     {n:02} / 12',9,True,teal)
    text(9,11,303,12,title,22,True)
    text(9,24,304,8,subtitle,10)
    extent=city if n<9 else pilot
    if compare:
        text(12,34,100,8,compare[0],11,True)
        text(119,34,100,8,compare[1],11,True)
        m=frame(9,43,104,118,ids,extent)
        frame(116,43,104,118,compare[2],extent)
    else:
        m=frame(9,34,211,127,ids,extent)
    box(225,34,86,127,'#F1F6F7')
    text(230,38,80,8,unit,11,True)
    for j,(c,name) in enumerate(legend):
        box(231,51+j*8.2,4.5,4.5,c)
        text(239,49+j*8.2,71,8,name,9)
    text(230,101,79,13,stat,18,True,teal)
    text(230,114,79,25,note,9)
    text(230,140,78,7,'↑  GRID NORTH',9,True)
    scale=QgsLayoutItemScaleBar(layout)
    scale.setStyle('Single Box')
    scale.setLinkedMap(m)
    scale.applyDefaultSize()
    scale.setUnits(Qgis.DistanceUnit.Kilometers)
    scale.setUnitsPerSegment(.5 if n>=9 else 5)
    scale.setNumberOfSegmentsLeft(0)
    scale.setNumberOfSegments(2)
    scale.setUnitLabel('km')
    layout.addLayoutItem(scale)
    scale.attemptMove(QgsLayoutPoint(230,148))
    text(9,163,305,7,'GBA wards   /   WorldPop 2025   /   Vonter GTFS, 9 Dec 2026   /   © OpenStreetMap contributors   /   WGS 84  •  UTM 43N',8)
    text(9,170,305,6,'Population and access are modelled estimates. Proposed stops and routes require field verification.',8)
    mgr.addLayout(layout)
    exporter=QgsLayoutExporter(layout)
    png=QgsLayoutExporter.ImageExportSettings()
    png.dpi=300
    png.generateWorldFile=False
    pdf=QgsLayoutExporter.PdfExportSettings()
    pdf.rasterizeWholeImage=True
    pdf.dpi=300
    assert exporter.exportToImage(str(out/(stem+'.png')),png)==0
    assert exporter.exportToPdf(str(out/(stem+'.pdf')),pdf)==0
    print(stem,flush=True)
plate(1,'Greater Bengaluru and its five corporations','The study covers 369 wards. Corporation boundaries provide the common geography for all city comparisons.',[15,13],legend1,'Corporation','369 wards','West 112   •   South 72\nNorth 72   •   Central 63\nEast 50')
plate(2,'Bus and metro networks','BMTC routes and stops are shown alongside the operational metro corridors. Route density does not measure frequency.',[24,27,2,1,12],[(purple,'Metro stations and lines'),(teal,'Active bus stops'),('#82aaba','BMTC route patterns'),(navy,'Corporation boundaries')],'Transport network','88 stations','The bus layer includes stops\njust beyond the city edge.\nThe map shows the city view.')
plate(3,'Population by ward','Each ward receives its share of the WorldPop cells that cross its boundary.',[12,11],population[:5],'Residents per ward','6.05 million','Residents with a usable\npopulation estimate. Ward\narea varies across the city.')
plate(4,'How far is a bus stop on foot?','Both views use a 400 m limit. Street barriers and missing connections change the result.',[12,61],access,'Bus access','31.33 points','Difference in covered share.\nGrey marks uncertain walks\nin the right panel.',('Straight line  •  82.84%','Network walk  •  51.51%',[12,62]))
plate(5,'Multimodal accessibility by demand cell','Walking, structural service availability and transfer convenience receive equal weight.',[12,25],score,'Index score','0.541','Population-weighted mean\namong residents with all\nthree component scores.')
plate(6,'Population-weighted ward accessibility','Each ward mean weights complete accessibility scores by the number of residents represented.',[12,35],score,'Weighted index','65.37%','Share of measured residents\nwith complete scores. Darker\nteal means better access.')
plate(7,'Where residents lack qualifying metro access','The outlined pilot is Kundalahalli in East. Unresolved residents remain in the denominator and outside the gap.',[52,12,39],gap[:5]+[(navy,'Kundalahalli pilot')],'Underserved share','17.47%','Citywide confirmed gap.\nThe corresponding share in\nKundalahalli is 51.60%.')
plate(8,'Bus connections at metro stations','The screen uses qualifying stops, distinct bus routes and the shortest confirmed transfer walk.',[41,27,12],station+[(purple,'Metro corridor')],'Transfer screen','11 weak','23 on watch, 42 stronger.\nTwelve stations need more\nevidence before grading.')
plate(9,'Kundalahalli feeder candidates','The pilot search screens road locations for spacing, pedestrian demand and an eligible metro connection.',[45,56,52,66],[(teal,'Retained site'),(gray,'Rejected location'),(navy,'Ward boundary')],'Candidate status','36 of 505','Desktop screening only.\nSeveral candidate records\ncan share one road node.')
plate(10,'Three proposed stops to Kundalahalli Metro','F548 runs from C0448 through C0093 and C0114 to the SAP Labs area. The final walk to gate B is 260 m.',[51,53,50,52,66],[(navy,'Boarding sites and ward'),(amber,'Proposed inbound route'),(purple,'Metro station')],'Proposed feeder','4.97 km','One inbound journey.\nThe return route and curb\nconditions need review.')
plate(11,'How the feeder changes metro access','Each point represents a demand cell. The comparison holds the population and ward boundary constant.',[52,63,66],scenario+[(amber,'Feeder path')],'Access status','+2,381','Additional residents with\naccess. The remaining gap\nis 21,356 residents.',('Existing  •  22.69%','Optimized  •  27.86%',[50,52,65,66]))
plate(12,'Kundalahalli field verification plan','Use the V numbers in the checklist. Four boarding sites and ten walking routes await field inspection.',[59,60,52,66],[(red,'Sample origin'),(purple,'Modelled walking path'),(navy,'Ward boundary')],'Field checks','0 of 14','No field observations yet.\nCheck gate B, crossings and\nboarding space first.')
target=Path('qgis/TransitGap_Bengaluru.qgz').absolute()
assert p.write(str(target))
tmp=target.with_suffix('.tmp')
with zipfile.ZipFile(target) as z,zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED) as dest:
    for n in z.namelist():
        data=z.read(n)
        if n.endswith('.qgs'):
            data=data.replace(str(Path('data/processed').absolute()).encode(),b'../data/processed')
            assert b'/workspace/' not in data
        dest.writestr(n,data)
tmp.replace(target)
for n,title in [(6,'03_population_weighted_accessibility'),(7,'04_underserved_population_and_pilot'),(11,'05_baseline_vs_optimized')]:
    shutil.copyfile(next(out.glob(f'{n:02}_*.png')),Path('presentation')/(title+'.png'))
