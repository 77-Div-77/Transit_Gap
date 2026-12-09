"""Restricted single inbound feeder, EPSG 32643. Run from the project folder."""
import csv,json,sqlite3,itertools,time,sys
from pathlib import Path
from collections import defaultdict
import numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from osgeo import ogr,osr
sys.path.insert(0,'.')
from src.network import Network
ogr.UseExceptions()
P=Path('data/processed')
R=Path('results/stage5')
R.mkdir(exist_ok=True,parents=True)
cfg=json.load(open('config/project.json'))
C=cfg['stage5']
snap_m=cfg['walking_snap_m']
budget=cfg['max_stops']
assert isinstance(budget,int) and budget>=0
bus_m=cfg['bus_m']
if len(sys.argv)>1:
    # Controlled pilot experiment using Stage 6 reclassification at fixed metro threshold.
    bus_m=int(sys.argv[1])
    R=Path('results/validation')/f'bus_{bus_m}'
    R.mkdir(parents=True,exist_ok=True)
db=sqlite3.connect(P/'TransitGap.gpkg')
db.execute("attach 'data/processed/Stage4.gpkg' as s")
db.row_factory=sqlite3.Row
src=ogr.Open(str(P/'TransitGap.gpkg'))
def features(name):
    return {f.GetFID():f for f in src.GetLayerByName(name)}
def xy(f):return f.geometry().GetPoint_2D()
def save(name,rows):
    if not rows:
        (R/(name+'.csv')).write_text('')
        return
    with open(R/(name+'.csv'),'w',newline='') as file:
        w=csv.DictWriter(file,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
wards={f['ward_uid']:f for f in features('wards').values()}
stops={f['stop_id']:f for f in features('stage3_stop_connectivity').values()}
stations={f['station_id']:f for f in features('stage3_stations').values()}
trans=list(db.execute("select * from stage3_transfers where status='connected' order by walk_m,stop_id,gate_id"))
G=np.load(P/'road_graph.npz')
X=G['xy']
bad={r[0] for r in db.execute("select node_id from road_nodes where barrier is not null and barrier!=''")}
edges={}
classes={}
adj=defaultdict(set)
for e,u,v,l,d,h in db.execute("""select edge_id,u,v,length_m,direction,highway from road_network
where highway in ('primary','secondary','tertiary','primary_link','secondary_link','tertiary_link','trunk','trunk_link','busway')
and coalesce(access,'yes') in ('yes','public','permissive','designated')
and coalesce(motor_vehicle,'yes') in ('yes','designated','permissive')
and coalesce(bus,'yes') in ('yes','designated','permissive')"""):
    if u in bad or v in bad:continue
    if d>=0:edges[u,v]=l
    if d<=0:edges[v,u]=l
    if h in ('primary','secondary','tertiary'):
        for a,b in [(u,v),(v,u)]:
            adj[a].add(b)
            classes[a]=h
nodes=np.array(sorted(adj))
tree=cKDTree(X[nodes])
def snap(pt):
    dist,i=tree.query(pt)
    return int(nodes[i]),float(dist)
def point(pt):
    p=ogr.Geometry(ogr.wkbPoint)
    p.AddPoint_2D(*pt)
    return p
anchors={}
for r in trans:
    n,d=snap(xy(stops[r['stop_id']]))
    if d<=C['offset'] and d+r['walk_m']<=cfg['transfer_m']:
        anchors.setdefault(n,dict(r,offset=d))
rank=[]
for w in db.execute('select * from ward_accessibility_statistics order by rank_absolute limit 20'):
    geom=wards[w['ward_uid']].geometry()
    center=geom.Centroid().GetPoint_2D()
    nearby=sorted({r['station_id'] for n,r in anchors.items() if np.linalg.norm(X[n]-center)<=C['radius']})
    roads=sum(len(adj[nodes[j]])>=3 and geom.Intersects(point(X[nodes[j]])) for j in tree.query_ball_point(center,6000))
    ready=1-w['gap_unsnapped_pop']/w['underserved_pop']
    score=100*(.35*w['underserved_pop']/24000+.25*w['underserved_pct']/100+.15*(1-w['weighted_A'])+.1*min(len(nearby)/3,1)+.05*min(w['stop_count']/10,1)+.05*min(roads/10,1)+.05*ready)
    rank.append(dict(ward_uid=w['ward_uid'],ward=w['ward_name'],gap=w['underserved_pop'],pct=w['underserved_pct'],A=w['weighted_A'],stations=len(nearby),stops=w['stop_count'],junctions=roads,snapped_share=ready,score=score,eligible=int(bool(nearby and roads and w['stop_count']))))
rank.sort(key=lambda r:(-r['eligible'],-r['score'],r['ward_uid']))
save('pilot_ranking',rank)
pilot=rank[0]
print(pilot)
uid=pilot['ward_uid']
area=wards[uid].geometry().Clone()
center=area.Centroid().GetPoint_2D()
anchors={n:r for n,r in anchors.items() if np.linalg.norm(X[n]-center)<=C['radius']}
print(len(anchors),len(edges),len(bad))
demand=[dict(r) for r in db.execute("""select d.cell_id,d.demand_x,d.demand_y,d.snap_ok,d.combined_status,a.ward_uid,a.population
 from underserved_demand d join demand_ward_allocation a using(cell_id) where a.ward_uid=? and a.population>0 order by d.cell_id""",(uid,))]
if len(sys.argv)>1:
    with open(R/'eligible.csv') as file:
        demand=[dict(cell_id=r['cell_id'],population=float(r['population']),demand_x=float(r['x']),demand_y=float(r['y']),snap_ok=int(r['snap']),combined_status=0,ward_uid=uid) for r in csv.DictReader(file)]
    pilot['gap']=sum(r['population'] for r in demand)
D=np.array([[r['demand_x'],r['demand_y']] for r in demand]).reshape(-1,2)
pop=np.array([r['population'] for r in demand])
assert abs(pop.sum()-pilot['gap'])<.001
walk=Network(P/'pedestrian_graph.npz')
orig=walk.snap(D,snap_m['demand']) if len(D) else None
gates={f['gate_id']:f for f in features('metro_entrances').values()}
for n,r in list(anchors.items()):
    dist=walk.distances_to(walk.snap(X[[n]],snap_m['bus']),walk.snap(np.array([xy(gates[r['gate_id']])]),snap_m['gate']),cfg['transfer_m'],local=True)[0]
    if not np.isfinite(dist):del anchors[n]
    else:r['node_walk']=float(dist)
u,v=np.array(list(edges)).T
graph=coo_matrix((list(edges.values()),(v,u)),shape=(len(X),len(X))).tocsr()
dist,pred=dijkstra(graph,indices=list(anchors),limit=C['length'],return_predecessors=True)
candidates=[]
for s,f in stops.items():
    if area.Intersects(f.geometry()):
        n,d=snap(xy(f))
        candidates.append((0,d,n,s,f['stop_name']))
for j in tree.query_ball_point(center,6000):
    n=int(nodes[j])
    if area.Intersects(point(X[n])):
        candidates.append((1 if len(adj[n])>=3 else 2,0.,n,'',''))
accepted={}
audit=[]
paths={}
coverage={}
dt=cKDTree(D)
for k,(priority,offset,n,s,name) in enumerate(sorted(candidates)):
    cid=f'C{k+1:04}'
    idx=np.array(dt.query_ball_point(X[n],bus_m+.0001),int)
    row=dict(candidate=cid,node=n,x=X[n,0],y=X[n,1],kind=['Existing stop area','New junction','New roadside'][priority],stop_id=s,stop_name=name,offset_m=offset,road=classes[n],status='Rejected',reason='',individual=0.)
    audit.append(row)
    if offset>C['offset']:row['reason']='Road offset'
    elif not len(idx):row['reason']='No nearby gap demand'
    elif any(np.linalg.norm(X[n]-X[m])<C['spacing'] for m in accepted):row['reason']='Spacing'
    else:
        choices=[]
        for j,a in enumerate(anchors):
            direct=np.linalg.norm(X[n]-X[a])
            if direct>0 and dist[j,n]<=min(C['length'],C['ratio']*direct):
                choices.append((j,a))
        if not choices:row['reason']='No eligible directed path within limits'
        else:
            wd=walk.distances_to(orig.select(idx),walk.snap(X[[n]],snap_m['bus']),bus_m,local=True)
            cover={int(i):float(d) for i,d in zip(idx,wd) if np.isfinite(d) and d<=bus_m and demand[i]['snap_ok']}
            if not cover:row['reason']='No confirmed pedestrian demand'
            else:
                accepted[n]=cid
                row.update(status='Desktop plausible',reason='Field check required',individual=sum(pop[i] for i in cover))
                coverage[cid]=cover
                for j,a in choices:
                    path=[n]
                    while path[-1]!=a:path.append(int(pred[j,path[-1]]))
                    paths[cid,a]=path
print('raw, accepted, paths',len(audit),len(accepted),len(paths))
save('candidate_audit',audit)
from scipy.optimize import milp,Bounds,LinearConstraint
from scripts.stage4 import add_layer
from scripts.stage3 import active_services
from zipfile import ZipFile
routes={}
lines={}
for k,((cid,a),path) in enumerate(paths.items(),1):
    rid=f'F{k:03}'
    r=anchors[a]
    length=sum(edges[i,j] for i,j in zip(path,path[1:]))
    chord=np.linalg.norm(X[path[0]]-X[a])
    line=ogr.Geometry(ogr.wkbLineString)
    for n in path:line.AddPoint_2D(*X[n])
    lines[rid]=line
    routes[rid]=dict(route=rid,origin=cid,station=r['station_name'],station_id=r['station_id'],gate=r['gate_id'],attachment=r['stop_name'],stop_id=r['stop_id'],terminal_node=a,offset_m=r['offset'],transfer_m=r['node_walk'],length_m=length,chord_m=chord,excess_m=length-chord,ratio=length/chord,eligible=' '.join(accepted[n] for n in path if n in accepted),scenario='Standalone inbound',nodes=' '.join(map(str,path)))
save('alternatives',list(routes.values()))
save('coverage_matrix',[dict(candidate=c,cell_id=demand[i]['cell_id'],walk_m=d,population=pop[i]) for c in coverage for i,d in sorted(coverage[c].items())])
def union(ids):return set().union(*(coverage[c] for c in ids))
def gain(ids):return float(pop[sorted(union(ids))].sum())
def solve(weights,sets,options,b):
    if not sets or not options or not b or not len(weights):return 0.,0.
    # Variables ordered as stop, covered cell, active route.
    ids=list(sets)
    m,n,q=len(ids),len(weights),len(options)
    entries=[]
    ub=[]
    def constraint(pairs,rhs):
        entries.extend((len(ub),i,v) for i,v in pairs)
        ub.append(rhs)
    constraint([(i,1) for i in range(m)],b)
    constraint([(m+n+i,1) for i in range(q)],1)
    for i,c in enumerate(ids):
        constraint([(i,1)]+[(m+n+j,-1) for j,o in enumerate(options) if c in o],0)
    for j in range(n):
        constraint([(m+j,1)]+[(i,-1) for i,c in enumerate(ids) if j in sets[c]],0)
    row,col,val=zip(*entries)
    mat=coo_matrix((val,(row,col)),shape=(len(ub),m+n+q)).tocsc()
    res=milp(np.r_[np.zeros(m),-np.array(weights),np.zeros(q)],integrality=1,bounds=Bounds(0,1),constraints=LinearConstraint(mat,-np.inf,ub),options={'mip_rel_gap':0.0})
    if res.status!=0:raise RuntimeError(res.message)
    assert max(abs(res.x-np.rint(res.x)))<1e-6 and max(mat@np.rint(res.x)-ub)<=0
    return -res.fun,res.mip_gap
assert solve([1],{},[],3)[0]==solve([1],{"x":{0}},[],3)[0]==solve([0],{"x":{0}},[{"x"}],1)[0]==0
assert solve([4,5,6],{'a':{0,1},'b':{1,2},'c':{0}},[{'a','b'},{'c'}],2)[0]==15
assert solve([4,5,6],{'a':{0,1},'b':{1,2}},[{'a'},{'b'}],2)[0]==11
options={rid:r['eligible'].split() for rid,r in routes.items()}
order=sorted(coverage,key=lambda c:(-gain([c]),c))
summary=[]
selections={}
for b in range(budget+1):
    t=time.perf_counter()
    objective,gap=solve(pop,coverage,list(options.values()),b)
    runtime=time.perf_counter()-t
    feasible={():''}
    for rid in sorted(routes,key=lambda r:(routes[r]['length_m'],r)):
        for j in range(1,b+1):
            for combo in itertools.combinations(sorted(options[rid]),j):feasible.setdefault(combo,rid)
    exact=min(feasible,key=lambda x:(-gain(x),len(x),routes[feasible[x]]['length_m'] if x else 0,x))
    assert abs(gain(exact)-objective)<1e-5
    greedy=()
    for c in order:
        more=tuple(sorted((*greedy,c)))
        if more in feasible and gain(more)>gain(greedy):greedy=more
    for method,ids in [('optimal',exact),('heuristic',greedy)]:
        rid=feasible[ids]
        route=routes.get(rid,{})
        selections[method,b]=(ids,rid)
        summary.append(dict(method=method,budget=b,selected=' '.join(ids),route=rid,station=route.get('station',''),length_m=route.get('length_m',0),excess_m=route.get('excess_m',0),gain=gain(ids),remaining=pop.sum()-gain(ids),overlap=sum(gain([c]) for c in ids)-gain(ids),status='No feasible positive gain' if not ids and b else 'Optimal' if method=='optimal' else 'Ranked',milp_seconds=runtime if method=='optimal' else '',gap=gap if method=='optimal' else '',feasible_sets=len(feasible)))
save('solutions',summary)
print(summary[-2:])
if not selections['optimal',budget][0]:
    print('No feasible intervention with positive gain under this budget. See solutions.csv.')
if len(sys.argv)>1:
    sys.exit(0)
srs=osr.SpatialReference()
srs.ImportFromEPSG(cfg['crs'])
srs.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
geo=srs.CloneGeogCS()
geo.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
transform=osr.CoordinateTransformation(srs,geo)
out=ogr.GetDriverByName('GPKG').CreateDataSource(str(P/'Stage5.temp.gpkg'))
def layer(name,rows,geoms):
    if not rows:return
    geoms=list(geoms)
    add_layer(out,name,geoms[0].GetGeometryType(),rows,geoms,srs)
layer('pilot_area',[pilot],[area])
layer('ranked_wards',rank,[wards[r['ward_uid']].geometry() for r in rank])
for name,ok in [('feeder_candidate_stops',True),('rejected_candidates',False)]:
    rows=[r for r in audit if (r['candidate'] in coverage)==ok]
    layer(name,rows,[point(X[r['node']]) for r in rows])
layer('feeder_route_alternatives',list(routes.values()),lines.values())
ids,rid=selections['optimal',budget]
covered=union(ids)
for name,indices in [('pilot_underserved_demand',range(len(D))),('newly_covered_population',sorted(covered)),('remaining_underserved_population',sorted(set(range(len(D)))-covered))]:
    layer(name,[demand[i] for i in indices],[point(D[i]) for i in indices])
save('demand',demand)
selected=[]
for method in ['optimal','heuristic']:
    rows=[]
    for b in range(1,budget+1):
        ids,rid=selections[method,b]
        if not rid:continue
        r=routes[rid]
        for c in ids:
            rec=next(z for z in audit if z['candidate']==c)
            lon,lat,_=transform.TransformPoint(rec['x'],rec['y'])
            rows.append(dict(**rec,method=method,budget=b,lon=lon,lat=lat,station=r['station'],route=rid,length_m=r['length_m'],transfer_m=r['transfer_m'],exclusive=gain(ids)-gain(set(ids)-{c}),max_walk=max(coverage[c].values()),mean_walk=sum(pop[i]*d for i,d in coverage[c].items())/rec['individual']))
    selected+=rows
    prefix='optimized' if method=='optimal' else method
    final=[r for r in rows if r['budget']==budget]
    layer(prefix+'_feeder_stops',final,[point(X[r['node']]) for r in final])
    if final:layer(prefix+'_feeder_routes',[routes[rid]],[lines[rid]])
save('selected_stops',selected)
ss=sorted(set(r['station_id'] for r in routes.values()))
layer('pilot_stations',[dict(station_id=s,station=stations[s]['station_name']) for s in ss],[stations[s].geometry() for s in ss])
with ZipFile('data/raw/bmtc.zip') as z:active=active_services(z)
patterns={p for p,s in db.execute('select distinct pattern_id,service_id from bmtc_trips') if s in active}
bus=src.GetLayerByName('bmtc_routes')
bus.SetSpatialFilter(area)
existing={}
for f in bus:
    if f['pattern_id'] in patterns and f.geometry() and f.geometry().Intersects(area):
        existing[f['pattern_id']]=(dict(pattern=f['pattern_id'],route=f['route_id']),f.geometry().Clone())
layer('existing_routes',[x[0] for x in existing.values()],[x[1] for x in existing.values()])
out=None
(P/'Stage5.temp.gpkg').replace(P/'Stage5.gpkg')
print(len(demand),len(existing),ss)
