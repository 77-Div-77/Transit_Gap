"""Render the evaluation atlas directly from Stage 6 tables and spatial layers."""
import csv,json,os,zipfile
from pathlib import Path
import numpy as np
from osgeo import ogr
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.collections import LineCollection
os.environ['QT_QPA_PLATFORM']='offscreen'
R=Path('results/stage6')
M=Path('maps/stage6')
M.mkdir(parents=True,exist_ok=True)
def read(n):
    with open(R/(n+'.csv')) as f:return list(csv.DictReader(f))
def arr(rows,k):return np.array([float(r[k]) for r in rows])
s=read('scenario_comparison')
b=read('intervention_budget_results')
h=read('threshold_sensitivity')
w=read('rank_stability')
l=read('route_constraint_sensitivity')
q=json.load(open(R/'quality.json'))
ink,teal,blue,red,gray='#132e46','#00766b','#3264a1','#bc4936','#737f92'
plt.rcParams.update({'font.size':12,'text.color':ink,'axes.labelcolor':ink,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,'xtick.color':ink,'ytick.color':ink,'pdf.fonttype':42})
pdf=PdfPages(M/'Stage6_Atlas.pdf')
def start(title,desc):
    global fig
    fig=plt.figure(figsize=(11.69,8.27))
    fig.text(.06,.928,'TRANSITGAP    /    KUNDALAHALLI                                      STAGE 6     •     %02d / 09'%(pdf.get_pagecount()+1),weight='bold',color=teal,fontsize=10)
    fig.text(.06,.85,title,weight='bold',fontsize=22)
    fig.text(.06,.797,desc,fontsize=11)
def end(name,note):
    fig.text(.06,.095,note,fontsize=10)
    fig.text(.06,.04,'WorldPop 2025    /    GBA wards    /    VTransit GTFS, 9 Dec 2026    /    © OpenStreetMap contributors    /    EPSG:32643',fontsize=9)
    pdf.savefig(fig)
    fig.savefig(M/(name+'.png'),dpi=300)
    plt.close(fig)
start('Three stops raise modelled coverage to 27.86%','Each row covers the same 46,005 residents. Unresolved access stays separate in every scenario.')
a=fig.add_axes([.19,.23,.74,.45])
left=np.zeros(3)
for j,(k,c,t) in enumerate([('covered',teal,'Qualifying access'),('remaining',red,'Confirmed gap'),('unknown',gray,'Unresolved')]):
    values=100*arr(s,k)/arr(s,'population')
    a.barh(range(3),values,left=left,color=c,height=.58)
    fig.text(.19+.25*j,.705,'■  '+t,color=c,weight='bold')
    for i,v in enumerate(values):a.text(left[i]+v/2,i,f'{v:.2f}%',ha='center',va='center',color='white',weight='bold')
    left+=values
a.set_yticks(range(3),['Existing','Heuristic','Optimized'])
a.invert_yaxis()
a.set_xlim(0,100)
a.set_xticks([])
a.tick_params(length=0)
end('01_coverage','Coverage rises by 5.18 percentage points relative to the existing service. The relative increase is 22.82%.')
start('The optimized route reaches 336 more residents','Additional residents with qualifying metro access compared with existing service.')
a=fig.add_axes([.14,.21,.73,.52])
v=arr(s,'gain')
a.bar(range(3),v,color=[gray,blue,teal],width=.52)
for i,x in enumerate(v):a.text(i,x+65,f'{x:,.0f}',ha='center',weight='bold',fontsize=16)
a.set_ylim(0,2750)
a.set_xticks(range(3),['Existing','Heuristic  /  F156','Optimized  /  F548'])
a.axhline(0,color=ink)
end('02_gain','F548 adds 535 m of inbound travel compared with F156. These estimates measure potential access, not passenger trips.')
start('Two stops deliver 85.9% of the three-stop gain','The optimizer adds 1,377 residents at the first stop, 668 at the second and 336 at the third.')
a=fig.add_axes([.14,.22,.74,.49])
for rows,c,t in [(b[:4],blue,'Heuristic'),(b[4:],teal,'Optimized')]:
    a.plot(range(4),arr(rows,'gain'),'-o',lw=3,color=c,label=t)
a.set_xticks(range(4))
a.set_xlabel('Stop budget')
a.set_ylabel('Additional residents')
a.grid(axis='y',alpha=.25)
a.legend(frameon=False)
end('03_budget','Each budget is solved independently. Equal gains at zero and one stop reflect the same selected sites.')
def heat(rows,key,n,m,xt,yt,xlab,ylab,fmt):
    a=fig.add_axes([.21,.235,.62,.47])
    z=arr(rows,key).reshape(n,m)
    a.imshow(z,cmap='GnBu',aspect='auto')
    a.set_xticks(range(m),xt)
    a.set_yticks(range(n),yt)
    a.set_xlabel(xlab,labelpad=10)
    a.set_ylabel(ylab,labelpad=10)
    a.tick_params(length=0,pad=8)
    for (i,j),v in np.ndenumerate(z):a.text(j,i,format(v,fmt),ha='center',va='center',weight='bold',color='white' if v>z.min()+.6*np.ptp(z) else ink)
start('Walking limits change the measured gap','Greater Bengaluru residents with qualifying metro access, as a percentage of measured population.')
heat(h,'city_pct',4,3,[600,800,1000],[300,400,500,800],'Direct metro walk (m)','Bus walk (m)','.2f')
end('04_thresholds','The reference is 400 m to a bus and 800 m to metro. The transfer walk stays at 400 m throughout.')
start('Ward rankings change little across index weights','Spearman correlation compares all 369 wards with the equal-weight ranking. The scale below is enlarged.')
a=fig.add_axes([.25,.23,.6,.46])
for i,r in enumerate(w[1:]):
    x=float(r['rho'])
    a.plot([.98,x],[i,i],lw=4,color=teal)
    a.scatter([x],[i],s=90,color=teal)
    a.text(x+.0006,i,f'{x:.4f}',va='center')
a.set_xlim(.98,1)
a.set_ylim(-.5,2.5)
a.set_yticks(range(3),['Walking emphasis','Service emphasis','Transfer emphasis'])
a.set_xlabel('Rank correlation with equal weights')
a.grid(axis='x',alpha=.2)
end('05_weights','34 wards remain in the lowest 37 under all four schemes. Kundalahalli ranks 13th or 14th from the bottom.')
start('Shorter route limits reduce potential gains','Maximum additional residents at up to three stops, within the fixed Stage 5 route catalogue.')
heat(l,'gain',6,4,[1.2,1.4,1.6,1.8],[3,4,4.5,5,6,7.5],'Maximum road length / straight-line distance','Maximum inbound length (km)',',.0f')
end('06_limits','A 5 km cap and a 1.4 ratio still admit F548. At 4.5 km and 1.8, the best option uses just two stops.')
start('What the checks establish','Network checks test implementation consistency. Field evidence is still outstanding.')
a=fig.add_axes([.055,.2,.89,.52])
a.axis('off')
table=a.table(cellText=[['Stop positions','5,100 of 5,160 matched','60 unmatched within 45 m'],['Station entrances','7 stations lack gates','Station proxies remain uncertain'],['Walking paths','10 of 10 decisions agree','Same graph, separate search'],['Bus patterns',str(q['patterns'])+' ordered patterns','Direction and gate checked'],['Road paths','555 checked','Turn permissions unverified'],['Field observations','0 of 14 visited','No measured accuracy yet']],colLabels=['Check','Result','Interpretation'],cellLoc='left',colLoc='left',bbox=[0,0,1,1],colWidths=[.25,.33,.42])
table.auto_set_font_size(False)
table.set_fontsize(11)
for (i,j),cell in table.get_celld().items():
    cell.set_facecolor(teal if not i else '#edf3f5' if i%2 else '#f9fbfb')
    cell.set_edgecolor('white')
    cell.get_text().set_color('white' if not i else ink)
end('07_validation','Independent positional and walking-distance errors cannot be calculated without a separate reliable reference.')
P=Path('data/processed')
src=ogr.Open(str(P/'TransitGap.gpkg'))
g=ogr.Open(str(P/'Stage5.gpkg'))
v=ogr.Open(str(P/'Stage6.gpkg'))
def segments(geom):
    if geom.GetPointCount():yield np.array(geom.GetPoints())[:,:2]
    else:
        for part in geom:yield from segments(part)
def seg(source,name):return [z for f in source.GetLayerByName(name) for z in segments(f.geometry())]
bound=seg(g,'pilot_area')
path=seg(g,'optimized_feeder_routes')
walks=seg(v,'walking_checks')
xmin,ymin=np.vstack(bound+path+walks).min(0)-340
xmax,ymax=np.vstack(bound+path+walks).max(0)+340
src.GetLayerByName('road_network').SetSpatialFilterRect(xmin,ymin,xmax,ymax)
roads=seg(src,'road_network')
def frame(rect):
    a=fig.add_axes(rect)
    a.set_aspect('equal')
    a.set(xlim=(xmin,xmax),ylim=(ymin,ymax))
    a.axis('off')
    for lines,c,width in [(roads,'#dce4e8',.45),(bound,ink,1.05)]:
        a.add_collection(LineCollection(lines,colors=c,linewidths=width,zorder=0))
    a.text(.88,.94,'↑ N',transform=a.transAxes,weight='bold',fontsize=9)
    a.plot([xmin+60,xmin+560],[ymin+100]*2,color=ink,lw=2)
    a.text(xmin+60,ymin+170,'500 m',fontsize=8)
    return a
start('Most confirmed gaps remain outside the feeder','The model changes access for 37 of 446 underserved cells. Points show cell locations and carry different populations.')
for j,title in enumerate(['Baseline   /   23,737 underserved','F548   /   21,356 remaining']):
    a=frame([.055+.45*j,.17,.43,.545])
    a.set_title(title,fontsize=13,weight='bold',color=ink)
    if j:a.add_collection(LineCollection(path,colors=blue,linewidths=1.6))
    for f in v.GetLayerByName('scenario_demand'):
        color=teal if j and f['optimized'] else {0:red,-1:gray,1:'#9fbdd1'}[f['baseline']]
        a.scatter(*f.geometry().GetPoint_2D(),s=11 if color==teal else 6,color=color,lw=0,zorder=4)
for j,(c,t) in enumerate([(red,'Gap'),(teal,'New access'),(gray,'Unresolved'),('#9fbdd1','Existing access'),(blue,'Feeder')]):fig.text(.09+.173*j,.126,'■ '+t,color=c,weight='bold',fontsize=10)
end('08_scenarios','The same ward shares and access rules apply in both panels. No unresolved residents count toward the gain.')
start('Field visits   /   all 14 sites await verification','Use the sample IDs to locate the checklist rows. Blue lines show modelled walks for comparison in the field.')
a=frame([.05,.149,.49,.59])
a.add_collection(LineCollection(walks,colors=blue,linewidths=1.3))
offsets=[(9,-4),(9,-2),(9,3),(-32,0),(-22,15),(-37,-10),(2,12),(10,0),(10,3),(8,1),(-33,3),(7,2),(8,1),(-36,-5)]
for j,r in enumerate(read('validation_samples')):
    z=(float(r['x']),float(r['y']))
    a.scatter(*z,s=18,color=red,zorder=5)
    a.annotate(r['sample_id'],z,xytext=offsets[j],textcoords='offset points',fontsize=8,weight='bold',color=ink,arrowprops=dict(arrowstyle='-',color=ink,lw=.6),bbox=dict(fc='white',ec='none',pad=.4))
for j,(label,body) in enumerate([('V01–V04    Boarding sites','Three optimized sites plus the heuristic site.\nCheck both the curb and the crossing.'),('V05–V08    Gate B transfers','Start at each mapped origin. V05 and V06\nare close together but have different walks.'),('V09–V11    Bus access','Check the 400 m boundary and a detour\nwhere a short straight line is misleading.'),('V12–V14    Direct metro','Check the 800 m boundary and access\nto the specified entrance.')]):
    fig.text(.54,.685-.14*j,label,weight='bold',color=teal)
    fig.text(.54,.628-.14*j,body,fontsize=10,linespacing=1.4)
end('09_field','Record the actual public route. If a point is inaccessible, document the obstruction and any changed origin.')
pdf.close()
from qgis.core import (QgsProject,QgsApplication,QgsSettings,QgsVectorLayer,QgsMarkerSymbol,QgsLineSymbol,QgsSingleSymbolRenderer,QgsPalLayerSettings,QgsVectorLayerSimpleLabeling,QgsTextFormat,QgsTextBufferSettings)
app=QgsApplication([],False)
app.initQgis()
QgsSettings().setValue('qgis/enableWALForSQLite3',False)
project=QgsProject.instance()
assert project.read(str(Path('qgis/TransitGap_Stage5.qgz').absolute()))
root=project.layerTreeRoot()
group=root.insertGroup(0,'Stage 6 • Field checks and scenarios')
layers=[]
for name,c in [('validation_samples',red),('walking_checks',blue),('scenario_demand',gray)]:
    layer=QgsVectorLayer(str((P/'Stage6.gpkg').absolute())+'|layername='+name,name,'ogr')
    assert layer.isValid()
    symbol=QgsLineSymbol.createSimple({'color':c,'width':'.65'}) if name=='walking_checks' else QgsMarkerSymbol.createSimple({'color':c,'size':'2.5' if name=='validation_samples' else '1','outline_color':'white'})
    layer.setRenderer(QgsSingleSymbolRenderer(symbol))
    if name=='validation_samples':
        lab=QgsPalLayerSettings()
        lab.fieldName='sample_id'
        fmt=QgsTextFormat()
        buf=QgsTextBufferSettings()
        buf.setEnabled(True)
        fmt.setBuffer(buf)
        lab.setFormat(fmt)
        layer.setLabeling(QgsVectorLayerSimpleLabeling(lab))
        layer.setLabelsEnabled(True)
    project.addMapLayer(layer,False)
    group.addLayer(layer).setItemVisibilityChecked(name!='scenario_demand')
    layers.append(layer)
root.setCustomLayerOrder(layers+[l for l in root.customLayerOrder() if l not in layers])
project.setTitle('TransitGap Bengaluru | Stage 6')
target=Path('qgis/TransitGap_Stage6.qgz').absolute()
assert project.write(str(target))
tmp=target.with_suffix('.tmp')
with zipfile.ZipFile(target) as z,zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED) as dest:
    for n in z.namelist():
        data=z.read(n)
        if n.endswith('.qgs'):
            data=data.replace(str(P.absolute()).encode(),b'../data/processed')
            assert b'/workspace/' not in data
        dest.writestr(n,data)
tmp.replace(target)
