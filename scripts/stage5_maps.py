"""Five map plates from the computed GeoPackage, plus styled QGIS layers."""
import os,csv,zipfile
from pathlib import Path
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from osgeo import ogr
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.collections import LineCollection
import numpy as np
from qgis.core import (QgsApplication,QgsProject,QgsVectorLayer,QgsMarkerSymbol,QgsLineSymbol,
                       QgsFillSymbol,QgsSingleSymbolRenderer,QgsSettings,QgsRectangle)
ogr.UseExceptions()
out=Path('maps/stage5')
out.mkdir(exist_ok=True,parents=True)
db=Path('data/processed/Stage5.gpkg').absolute()
g=ogr.Open(str(db))
base=ogr.Open('data/processed/TransitGap.gpkg')
def read(name):return list(g.GetLayerByName(name))
def parts(geom):
    if geom.GetPointCount():yield np.array(geom.GetPoints())[:,:2]
    else:
        for part in geom:yield from parts(part)
def lines(features):
    return [p for f in features for p in parts(f.geometry())]
ward=read('pilot_area')[0]
boundary=lines([ward])
route=lines(read('optimized_feeder_routes'))
xmin,ymin=np.vstack(boundary+route).min(0)-320
xmax,ymax=np.vstack(boundary+route).max(0)+320
road=base.GetLayerByName('road_network')
road.SetSpatialFilterRect(xmin,ymin,xmax,ymax)
roads=lines(road)
navy='#162f46'
red='#c24436'
blue='#2066a0'
green='#007867'
slate='#8c96a5'
gold='#e69c26'
figs=PdfPages(out/'Stage5_Atlas.pdf')
def begin(title,sub,num,panels=1):
    global fig
    fig=plt.figure(figsize=(11.69,8.27))
    fig.text(.045,.938,f'TRANSITGAP   /   BENGALURU                                         FEEDER STUDY     •     {num:02d} / 05',fontsize=10,color=green,weight='bold')
    fig.text(.045,.873,title,fontsize=23,weight='bold',color=navy)
    fig.text(.045,.826,sub,fontsize=11,color=navy)
    fig.text(.045,.035,'WorldPop 2025   /   GBA wards   /   VTransit GTFS, 9 Dec 2026   /   © OpenStreetMap contributors   /   EPSG:32643',fontsize=9,color=navy)
    return [fig.add_axes([.045+i*.46,.11,.435 if panels==2 else .59,.65]) for i in range(panels)]
def line(ax,seg,c,w,z=2,alpha=1):
    ax.add_collection(LineCollection(seg,colors=c,linewidths=w,zorder=z,alpha=alpha))
def frame(ax,city=False):
    ax.set_aspect('equal')
    ax.axis('off')
    if city:
        allwards=lines(base.GetLayerByName('wards'))
        line(ax,allwards,'#c2cbd1',.35)
        line(ax,lines(base.GetLayerByName('corporations')),navy,.65)
        ax.autoscale()
    else:
        ax.set(xlim=(xmin,xmax),ylim=(ymin,ymax))
        line(ax,roads,'#dce2e5',.45,0)
        line(ax,boundary,navy,1.2,3)
    ax.text(.86,.95,'↑ N',transform=ax.transAxes,color=navy,weight='bold')
    x0,x1=ax.get_xlim()
    y0,y1=ax.get_ylim()
    x=x0+.04*(x1-x0)
    y=y0+.035*(y1-y0)
    size=5000 if city else 500
    ax.plot([x,x+size],[y,y],color=navy,lw=2,zorder=10)
    ax.text(x,y+.014*(y1-y0),'5 km' if city else '500 m',fontsize=8,color=navy)
def dots(ax,name,color,size=10,z=4):
    pts=read(name)
    a=np.array([f.geometry().GetPoint_2D() for f in pts])
    ax.scatter(*a.T,s=size,color=color,edgecolor='white',lw=.25,zorder=z)
def side(value,desc,labels,notes):
    fig.text(.66,.685,value,fontsize=27,weight='bold',color=green)
    fig.text(.66,.61,desc,fontsize=11,color=navy,linespacing=1.45)
    for i,(c,t) in enumerate(labels):
        fig.text(.66,.53-i*.045,'■',color=c,fontsize=13)
        fig.text(.685,.53-i*.045,t,color=navy,fontsize=10)
    fig.text(.66,.16,notes,color=navy,fontsize=10,linespacing=1.55)
def finish(name):
    figs.savefig(fig)
    fig.savefig(out/(name+'.png'),dpi=300)
    plt.close(fig)
ax,=begin('Why Kundalahalli ranks first','The shortlist covers the twenty wards with the largest confirmed population gaps.',1)
frame(ax,True)
for f in read('ranked_wards'):
    for p in parts(f.geometry()):
        ax.fill(*p.T,color=red if f['ward_uid']==ward['ward_uid'] else blue if f['eligible'] else '#bcc4cf',zorder=3)
x,y=ward.geometry().Centroid().GetPoint_2D()
ax.annotate('Kundalahalli',(x,y),xytext=(-95,40),textcoords='offset points',arrowprops=dict(arrowstyle='->',color=navy),bbox=dict(fc='white',ec='none'),zorder=6)
side('83.35 / 100','Pilot selection score\nEast corporation  •  Ward 37',[(red,'Selected ward'),(blue,'Other eligible wards'),('#bcc4cf','Failed a feasibility screen')],'23,737 residents lack qualifying access.\nSeven stations passed the initial proximity\nscreen. Six have modelled feeder paths.')
finish('01_selection')
ax,=begin('Which boarding sites pass the screen?','The search includes existing stop areas and road nodes inside the pilot ward.',2)
frame(ax)
dots(ax,'rejected_candidates',slate,9)
dots(ax,'feeder_candidate_stops',green,30,5)
side('36 of 505','Sites with a feasible inbound path\nafter network and spacing checks.',[(green,'Desktop candidate'),(slate,'Rejected location'),(navy,'Ward boundary')],'Points can coincide at a road node.\nAll retained sites require inspection of\nboarding space, crossings and restrictions.')
finish('02_screen')
ax,=begin('Existing bus corridors and unmet demand','Active BMTC shapes show where buses run. A passing route alone does not establish metro access.',3)
frame(ax)
line(ax,lines(read('existing_routes')),blue,.7,1,.25)
dots(ax,'pilot_underserved_demand',red,12)
dots(ax,'pilot_stations',green,48)
side('446 cells','Positive ward shares with a confirmed\nbaseline gap, including unsnapped cells.',[(red,'Underserved demand'),(blue,'Existing bus patterns'),(green,'Metro stations in view'),(navy,'Ward boundary')],'225 active patterns intersect the ward.\nDots locate demand cells. Population\nweights vary across cells.')
finish('03_baseline')
ax,=begin('One inbound feeder to Kundalahalli Metro','F548 links three proposed stops to the SAP Labs transfer area. The final walk to gate B is 260 m.',4)
frame(ax)
line(ax,lines(read('feeder_route_alternatives')),'#91a9bd',1.0,1)
line(ax,route,green,2.8,5)
dots(ax,'optimized_feeder_stops',red,55,7)
for f in read('optimized_feeder_stops'):
    ax.annotate(f['candidate'],f.geometry().GetPoint_2D(),xytext=(9,0),textcoords='offset points',fontsize=9,weight='bold',bbox=dict(fc='white',ec='none',pad=1),zorder=9)
ax.scatter(*route[0][-1],s=70,marker='s',color=navy,zorder=8)
ax.annotate('SAP Labs',route[0][-1],xytext=(9,0),textcoords='offset points',fontsize=9,bbox=dict(fc='white',ec='none'),zorder=9)
side('4.97 km','One-way road length\nC0448 → C0093 → C0114 → SAP Labs',[(green,'Selected inbound route'),(red,'Proposed boarding sites'),(navy,'Transfer area'),('#91a9bd','Other paths in view')],'The service is a standalone proposal.\nThe return path and operational permission\nremain unverified.')
finish('04_route')
a,b=begin('Where would the feeder change access?','Only residents already classified as underserved enter the comparison. Unresolved access stays separate.',5,2)
for ax in [a,b]:frame(ax)
dots(a,'pilot_underserved_demand',red,12)
dots(b,'remaining_underserved_population',red,12)
dots(b,'newly_covered_population',green,16,5)
line(b,route,blue,1.3,3)
a.set_title('Baseline   /   23,737 underserved',color=navy,weight='bold')
b.set_title('F548   /   21,356 still underserved',color=navy,weight='bold')
fig.text(.18,.075,'●  Remaining gap',color=red,weight='bold')
fig.text(.405,.075,'●  2,381 newly covered',color=green,weight='bold')
fig.text(.68,.075,'━  Feeder path',color=blue,weight='bold')
finish('05_change')
figs.close()
app=QgsApplication([],False)
app.initQgis()
QgsSettings().setValue('qgis/enableWALForSQLite3',False)
project=QgsProject.instance()
assert project.read(str(Path('qgis/TransitGap_Stage4.qgz').absolute()))
root=project.layerTreeRoot()
for item in root.findLayers():item.setItemVisibilityChecked(False)
group=root.insertGroup(0,'Stage 5 • Kundalahalli feeder')
layers=[]
for name,c,size in [('optimized_feeder_stops',red,3),('pilot_stations',navy,3),('optimized_feeder_routes',green,1),('newly_covered_population',green,1.6),('remaining_underserved_population',red,1.2),('pilot_area',navy,.4),('heuristic_feeder_stops',gold,3),('heuristic_feeder_routes',gold,1),('feeder_candidate_stops',blue,2),('rejected_candidates',slate,1),('feeder_route_alternatives',slate,.15),('existing_routes',blue,.2),('pilot_underserved_demand',red,1),('ranked_wards',blue,.4)]:
    l=QgsVectorLayer(str(db)+'|layername='+name,name,'ogr')
    assert l.isValid()
    symbol=[QgsMarkerSymbol,QgsLineSymbol,QgsFillSymbol][int(l.geometryType())].createSimple({'color':c,'size':str(size),'width':str(size),'outline_width':'.15','outline_color':'white'} if int(l.geometryType())!=2 else {'style':'no','outline_color':c,'outline_width':'.5'})
    l.setRenderer(QgsSingleSymbolRenderer(symbol))
    project.addMapLayer(l,False)
    group.addLayer(l).setItemVisibilityChecked(len(layers)<6)
    layers.append(l)
root.setCustomLayerOrder(layers+[l for l in root.customLayerOrder() if l not in layers])
root.setHasCustomLayerOrder(True)
from qgis.core import QgsReferencedRectangle
project.viewSettings().setDefaultViewExtent(QgsReferencedRectangle(QgsRectangle(xmin,ymin,xmax,ymax),project.crs()))
project.setTitle('TransitGap Bengaluru | Stage 5')
target=Path('qgis/TransitGap_Stage5.qgz').absolute()
assert project.write(str(target))
tmp=target.with_suffix('.tmp')
with zipfile.ZipFile(target) as z,zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED) as dest:
    for n in z.namelist():
        data=z.read(n)
        if n.endswith('.qgs'):
            data=data.replace(str(db.parent).encode(),b'../data/processed')
            assert b'/workspace/' not in data
        dest.writestr(n,data)
tmp.replace(target)
