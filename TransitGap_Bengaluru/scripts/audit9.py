"""Additional diagnostics on immutable Stage 3–6 outputs. Run from project root."""
import csv,sqlite3,json,itertools,sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from scipy.sparse.csgraph import dijkstra
from scipy.sparse import coo_matrix
from osgeo import ogr,osr
sys.path.insert(0,'.')
from src.network import Network
from scripts.stage4 import add_layer
P=Path('data/processed')
R=Path('results/validation')
C=json.load(open('config/project.json'))
B,M=C['bus_m'],C['metro_m']
def read(name):
    with open('results/'+name+'.csv') as f:return list(csv.DictReader(f))
def save(name,rows):
    with (R/(name+'.csv')).open('w') as f:
        w=csv.DictWriter(f,fieldnames=rows[0])
        w.writeheader()
        w.writerows(rows)
db=sqlite3.connect(P/'TransitGap.gpkg')
db.row_factory=sqlite3.Row
db.execute("attach 'data/processed/Stage4.gpkg' as a")
db.execute("attach 'data/processed/Stage5.gpkg' as b")
g=ogr.Open(str(P/'TransitGap.gpkg'))
def fs(t):return list(g.GetLayerByName(t))
def xy(f):return f.geometry().GetPoint_2D()
srs=osr.SpatialReference()
srs.ImportFromEPSG(C['crs'])
srs.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
geo=srs.CloneGeogCS()
geo.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
ll=osr.CoordinateTransformation(srs,geo)
def coord(x):return ll.TransformPoint(*x)[:2]
cells=list(db.execute('select s.*,d.snap_ok,d.demand_x,d.demand_y from stage3_demand_access s join demand_accessibility_index d using(cell_id) order by cell_id'))
def arr(k,default=np.inf):return np.array([r[k] if r[k]!=None else default for r in cells])
D=np.c_[arr('demand_x'),arr('demand_y')]
p=arr('known_pop',0)
u=arr('combined_status')<0
ok=arr('snap_ok')==1
stations=fs('stage3_stations')
gates=[f for f in fs('metro_entrances') if f['station_id'] in {s['station_id'] for s in stations}]
bus=fs('stage3_stop_connectivity')
walk=Network(P/'pedestrian_graph.npz')
gs=walk.snap(np.array(list(map(xy,gates))),C['walking_snap_m']['gate'])
bs=walk.snap(np.array(list(map(xy,bus))),C['walking_snap_m']['bus'])
def near(features,t):
    return cKDTree(np.array(list(map(xy,features))).reshape(-1,2)).query(D)[0]<=t+1e-8
link=arr('linked_straight_m')<=B
metro=arr('metro_straight_m')<=M
flags={'origin outside tolerance':~ok&(link|metro),
'station proxy only':near([s for s in stations if s['proxy_only']],M),
'unsupported gate':near([f for f,e in zip(gates,gs.edge) if e<0],M),
'unsupported linked stop':near([f for f,e in zip(bus,bs.edge) if e<0 and f['linked']],B),
'possible route or transfer':near([f for f in bus if f['possible_connection']],B),
'no routed gate within search':ok&metro&~np.isfinite(arr('metro_network_m')),
'no routed linked stop within search':ok&link&~np.isfinite(arr('linked_network_m'))}
causes=[]
sample=[]
left=u.copy()
for name,mask in flags.items():
    for kind,sel in [('overlap',u&mask),('first match',left&mask)]:
        causes.append(dict(type=kind,trigger=name,cells=sel.sum(),population=p[sel].sum()))
    ids=np.flatnonzero(left&mask&(p>0))
    for i in ids[np.linspace(0,len(ids)-1,min(3,len(ids)),dtype=int)]:
        x,y=coord(D[i])
        sample.append(dict(cell=cells[i]['cell_id'],lon=x,lat=y,people=p[i],triggers=' / '.join(k for k,v in flags.items() if v[i]),linked_m=cells[i]['linked_network_m'],gate_m=cells[i]['metro_network_m']))
    left&=~mask
assert not left.any(),left.sum()
save('unresolved_accessibility_causes',causes)
save('uncertainty_samples',sample)
A=p[arr('combined_status')==1].sum()
U=p[u].sum()
N=p.sum()
summary=[]
for scope in ['ward','corporation']:
    rows=read('tables/'+scope+'_statistics')
    for k,total in zip(['population','combined_pop','combined_unknown_pop','underserved_pop'],[N,A,U,N-A-U]):
        assert abs(sum(float(r[k]) for r in rows)-total)<.001
    for r in sorted(rows,key=lambda r:-float(r['combined_unknown_pct'])):
        summary.append(dict(scope=scope,area=r.get('ward_name',r['corporation']),corp=r['corporation'],population=r['population'],unresolved=r['combined_unknown_pop'],pct=r['combined_unknown_pct']))
save('uncertainty_summary',summary)
print(N,A,U,100*A/(N-U),100*(A+U)/N,summary[0],summary[-5],flush=True)
tol=[]
for t in [50,75,100]:
    matched=walk.snap(D,t).edge>=0
    if t==75:assert np.array_equal(matched,ok)
    tol.append(dict(tolerance_m=t,matched_cells=matched.sum(),matched_pop=p[matched].sum(),unresolved_with_snap=p[matched&u].sum(),newly_snappable_unknown=p[matched&u&~ok].sum()))
save('snap_sensitivity',tol)
del walk
fields=read('stage6/field_verification_checklist')
for j,r in enumerate(fields):
    r.update(order=j+1,lead=['Divyanshu','Punith','Avi','Harsh'][np.searchsorted([3,8,11],j+1)],start_link=f"https://maps.google.com/?q={r['latitude']},{r['longitude']}",end_link=f"https://maps.google.com/?q={r['end_lat']},{r['end_lon']}" if r['end_lon'] else '',extra='Inspect both curbs and turning space' if j<5 else 'Record crossing barriers and actual public path')
save('field_team',fields)
positions=[]
for kind,features,key in [('station',stations,'station_id'),('gate',gates,'gate_id'),('bus',bus,'stop_id')]:
    for f in features:
        if kind=='station' or f[key] in {r['origin'] for r in fields}|{r['destination'] for r in fields}:
            x,y=coord(xy(f))
            positions.append(dict(kind=kind,id=f[key],name=f['station_name'] if kind=='station' else f['stop_name'] if kind=='bus' else f['station_id'],longitude=x,latitude=y,proxy=f['proxy_only'] if kind=='station' else '',reference_lon='',reference_lat='',source='No independent survey',date='',independent=False,error_m=''))
save('position_review',positions)
matrix=read('stage5/coverage_matrix')
demand={r['cell_id']:float(r['population']) for r in read('stage5/demand')}
gap={r['cell_id'] for r in cells if r['combined_status']==0}
assert demand.keys()<=gap
sets={}
for r in matrix:
    assert float(r['walk_m'])<=B and demand[r['cell_id']]==float(r['population'])
    sets.setdefault(r['candidate'],set()).add(r['cell_id'])
assert sum(map(len,sets.values()))==len(matrix)
routes={r['route']:r for r in read('stage5/alternatives')}
feasible={():0}
for r in routes.values():
    assert float(r['length_m'])<=C['stage5']['length'] and float(r['ratio'])<=C['stage5']['ratio'] and float(r['transfer_m'])<=C['transfer_m']
    for b in range(1,4):
        for ids in itertools.combinations(sorted(r['eligible'].split()),b):
            feasible[ids]=sum(demand[i] for i in sorted(set.union(*(sets[c] for c in ids))))
comparison=[]
for r in read('stage6/intervention_budget_results'):
    k=int(r['budget'])
    ids=tuple(sorted(r['selected'].split()))
    options=[v for a,v in feasible.items() if len(a)<=k]
    assert len(options)==[1,37,273,1210][k]
    if ids:assert set(ids)<=set(routes[r['route']]['eligible'].split())
    v=feasible[ids]
    if r['method']=='optimal':assert abs(v-max(options))<1e-5
    assert abs(float(r['gain'])-v)<1e-5 and abs((float(r['baseline'])+v)*100/float(r['population'])-float(r['coverage_pct']))<1e-6
    comparison.append(dict(method=r['method'],budget=k,reference=r['gain'],recomputed=v,delta=round(v-float(r['gain']),6),sets=len(options),reason='Unique demand union reproduced',evidence='stage5/coverage_matrix.csv + alternatives.csv'))
save('comparison',comparison)
regen=[]
for b in [300,400,500]:
    old=next(r for r in read('stage6/threshold_sensitivity') if int(r['bus_m'])==b and int(r['metro_m'])==M)
    def new(file):return read(f'validation/bus_{b}/'+file)
    best=new('solutions')[-2]
    regen.append(dict(bus=b,fixed_gain=old['gain'],new_gain=best['gain'],fixed_stops=old['selected'],new_stops=best['selected'],routes=len(new('alternatives')),candidates=sum(r['status']=='Desktop plausible' for r in new('candidate_audit')),station=best['station'],length=best['length_m'],status=best['status']))
    if b==B:assert abs(float(old['gain'])-float(best['gain']))<1e-6
save('regeneration',regen)
# Match Stage 5 road access filters. No inferred turn permissions.
X=np.load(P/'road_graph.npz')['xy']
bad={r[0] for r in db.execute("select node_id from road_nodes where coalesce(barrier,'')!=''")}
edges={}
for i,j,d,l in db.execute("""select u,v,direction,length_m from road_network
where highway in ('primary','secondary','tertiary','primary_link','secondary_link','tertiary_link','trunk','trunk_link','busway')
and coalesce(access,'yes') in ('yes','public','permissive','designated')
and coalesce(motor_vehicle,'yes') in ('yes','designated','permissive')
and coalesce(bus,'yes') in ('yes','designated','permissive')"""):
    if i in bad or j in bad:continue
    if d>=0:edges[i,j]=l
    if d<=0:edges[j,i]=l
i,j=np.array(list(edges)).T
graph=coo_matrix((list(edges.values()),(i,j)),shape=(len(X),len(X))).tocsr()
def path(stops):
    seq=[stops[0]]
    for a,b in zip(stops,stops[1:]):
        d,pr=dijkstra(graph,indices=a,return_predecessors=True)
        if not np.isfinite(d[b]):return []
        leg=[b]
        while leg[-1]!=a:leg.append(int(pr[leg[-1]]))
        seq.extend(leg[-2::-1])
    return seq
def length(seq):return sum(edges[a,b] for a,b in zip(seq,seq[1:]))
def turns(seq):return [b for a,b,c in zip(seq,seq[1:],seq[2:]) if a==c]
nodes={r['candidate']:int(r['node']) for r in read('stage5/candidate_audit')}
lines=[]
info=[]
def draw(name,seq):
    line=ogr.Geometry(ogr.wkbLineString)
    for n in seq:line.AddPoint_2D(*X[n])
    lines.append(line)
    info.append(dict(path=name,metres=length(seq),reversals=len(turns(seq)),one_way_edges=sum((b,a) not in edges for a,b in zip(seq,seq[1:]))))
checks=[]
for rid,ids in [('F156',['C0093','C0114']),('F548',['C0448','C0093','C0114'])]:
    seq=list(map(int,routes[rid]['nodes'].split()))
    assert abs(length(seq)-float(routes[rid]['length_m']))<1e-5
    draw(rid+' inbound',seq)
    back=path([seq[-1]]+[nodes[k] for k in ids[::-1]])
    if back:draw(rid+' return',back)
    checks.append(dict(route=rid,inbound=length(seq),outbound=length(back) or None,round_trip=length(seq)+length(back) if back else None,reverse_order=' '.join(ids[::-1]),immediate_reversals=' '.join(map(str,turns(seq[-2:]+back[1:]+seq[1:2]))) if back else 'no path',return_nodes=' '.join(map(str,back))))
save('round_trip',checks)
local=list(db.execute("""select distinct e.pattern,e.route,w.board_stop,w.alight_stop,w.board_order,w.alight_order,w.direction_id,w.gate_id,r.route_name
from existing_routes e join stage3_route_witnesses w on e.pattern=w.pattern_id join bmtc_routes r on r.pattern_id=e.pattern where w.station_id='KDNH' order by e.pattern,w.board_order"""))
print('witnesses',len(local),flush=True)
stop={f['stop_id']:xy(f) for f in bus}
tree=cKDTree(X[np.unique(i)])
roadnodes=np.unique(i)
pats={z["pattern"] for z in local}
shape={f['pattern_id']:f.geometry().Clone() for f in fs('bmtc_routes') if f.geometry() and f['pattern_id'] in pats}
review=[]
seen=set()
for z in sorted(local,key=lambda z:np.linalg.norm(X[nodes['C0114']]-stop[z['board_stop']])):
    sid=z['board_stop']
    if sid in seen:continue
    seen.add(sid)
    off,index=tree.query(stop[sid])
    n=int(roadnodes[index])
    line=shape[z['pattern']]
    offset=line.Distance(ogr.CreateGeometryFromWkt('POINT (%s %s)'%stop[sid]))
    if off>35 or offset>35 or n==nodes['C0114']:continue
    loop=path([n,nodes['C0114'],n])
    if not loop:continue
    draw('Trial '+sid,loop)
    review.append(dict(z,attachment=n,road_offset=off,shape_stop_offset=offset,original_m=line.Length(),loop_m=length(loop),modified_proxy_m=line.Length()+length(loop),reversals=len(turns(loop)),candidate='C0114',upper_gain=sum(demand[k] for k in sets['C0114']),status='Unverified splice and turn permissions'))
    if len(review)==5:break
if review:save('extensions',review)
save('local_connections',[dict(z) for z in local])
out=ogr.GetDriverByName('GPKG').CreateDataSource(str(P/'Review.gpkg'))
add_layer(out,'directed_trials',ogr.wkbLineString,info,lines,srs)
out=None
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
from matplotlib.collections import PatchCollection
from matplotlib.colors import LinearSegmentedColormap
fig,ax=plt.subplots(figsize=(9,8))
patches=[]
values=[]
data={r['ward_uid']:float(r['combined_unknown_pct']) for r in read('tables/ward_statistics')}
for f in fs('wards'):
    geom=ogr.ForceToMultiPolygon(f.geometry().Clone())
    for poly in geom:
        patches.append(Polygon(poly.GetGeometryRef(0).GetPoints()))
        values.append(data[f['ward_uid']])
pc=PatchCollection(patches,cmap=LinearSegmentedColormap.from_list('pop',['#F8FAFB','#D6A044','#C65A45','#102D3D']),edgecolor='white',linewidth=.35)
pc.set_array(np.array(values))
pc.set_clim(0,100)
ax.add_collection(pc)
ax.autoscale()
ax.set_aspect('equal')
ax.axis('off')
fig.colorbar(pc,ax=ax,shrink=.65,label='Share of measured ward population (%)')
ax.set_title('Bengaluru  /  Unresolved metro access',fontsize=18,color='#102D3D')
fig.text(.1,.035,'GBA wards  •  WorldPop 2025  •  OSM and GTFS, 9 Dec 2026 model  •  North up')
fig.savefig(R/'uncertainty.png',dpi=300)
fig,ax=plt.subplots(figsize=(9,4))
for j,r in enumerate(regen):
    ax.plot([j,j],[0,float(r['new_gain'])],color='#14877D',lw=25)
    ax.text(j,float(r['new_gain'])+80,f"{float(r['new_gain']):,.0f} people",ha='center')
ax.set(xticks=range(3),xticklabels=[f"{r['bus']} m  /  {r['candidates']} sites" for r in regen],ylim=(0,2800),xlim=(-.5,2.5),ylabel='Additional residents',title='Kundalahalli  /  Rebuilt and fixed catalogues give the same gains')
ax.spines[['top','right']].set_visible(False)
fig.tight_layout()
fig.savefig(R/'regeneration.png',dpi=240)
