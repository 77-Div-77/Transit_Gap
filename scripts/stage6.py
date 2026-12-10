"""Stage 6. Run from the project root with Debian system Python."""
import csv,sqlite3,json,sys,itertools,time
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from scipy.stats import spearmanr,rankdata
from osgeo import ogr,osr
sys.path.insert(0,'.')
from src.network import Network
from scripts.stage3 import classify
from scripts.stage4 import add_layer
cfg=json.load(open('config/project.json'))
C=cfg['stage5']
Bwalk,Mwalk,Twalk,K=[cfg[k] for k in ('bus_m','metro_m','transfer_m','max_stops')]
sn=cfg['walking_snap_m']
P=Path('data/processed')
R=Path('results/stage6')
R.mkdir(exist_ok=True,parents=True)
def read(name):
    with open('results/stage5/'+name+'.csv') as f:return list(csv.DictReader(f))
def save(name,rows):
    with open(R/(name+'.csv'),'w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
db=sqlite3.connect(P/'TransitGap.gpkg')
db.row_factory=sqlite3.Row
db.execute("attach 'data/processed/Stage4.gpkg' as a")
db.execute("attach 'data/processed/Stage5.gpkg' as b")
g=ogr.Open(str(P/'TransitGap.gpkg'))
def features(name):return list(g.GetLayerByName(name))
def xy(f):return f.geometry().GetPoint_2D()
def pts(fs):return np.array([xy(f) for f in fs]).reshape(-1,2)
def point(p):
    f=ogr.Geometry(ogr.wkbPoint)
    f.AddPoint_2D(*p)
    return f
uid=read('pilot_ranking')[0]['ward_uid']
ward=db.execute('select * from ward_accessibility_statistics where ward_uid=?',(uid,)).fetchone()
N=ward['population']
B=ward['combined_pop']
U=ward['combined_unknown_pop']
G=ward['underserved_pop']
bus=features('stage3_stop_connectivity')
stations=features('stage3_stations')
gates=[f for f in features('metro_entrances') if f['station_id'] in {s['station_id'] for s in stations}]
walk=Network(P/'pedestrian_graph.npz')
bs=walk.snap(pts(bus),sn['bus'])
gs=walk.snap(pts(gates),sn['gate'])
cells=list(db.execute("""select s.*,d.demand_x,d.demand_y,d.snap_ok,d.W,d.S,d.T,coalesce(w.population,0) as pilot
from stage3_demand_access s join demand_accessibility_index d using(cell_id)
left join demand_ward_allocation w on w.cell_id=s.cell_id and w.ward_uid=? order by s.cell_id""",(uid,)))
D=np.array([[r['demand_x'],r['demand_y']] for r in cells])
def col(k,missing=np.inf):return np.array([r[k] if r[k] is not None else missing for r in cells])
pop=col('known_pop',0)
p=col('pilot')
assert abs(p.sum()-N)<.001
ok=col('snap_ok').astype(bool)
idx={r['cell_id']:i for i,r in enumerate(cells)}
uncertain={'bus':pts(bus)[bs.edge<0],'linked':pts([f for j,f in enumerate(bus) if f['possible_connection'] or (f['linked'] and bs.edge[j]<0)]),'metro':np.vstack([pts(gates)[gs.edge<0],pts([s for s in stations if s['proxy_only']])])}
unknown={k:cKDTree(v).query(D)[0] for k,v in uncertain.items()}
def state(k,t):return classify(col(k+'_straight_m'),col(k+'_network_m'),t,ok,unknown[k])
cand={r['candidate']:r for r in read('candidate_audit') if r['status']=='Desktop plausible'}
routes=read('alternatives')
pilot=np.where((p>0)&ok)[0]
orig=walk.snap(D[pilot],sn['demand'])
dist={}
for c,r in cand.items():
    dest=walk.snap(np.array([[float(r['x']),float(r['y'])]]),sn['bus'])
    dist[c]=walk.distances_to(orig,dest,max(800,Bwalk),local=True)
def optimize(status,t,length,ratio,budget=K,heur=False):
    start=time.perf_counter()
    cover={c:set(pilot[(v<=t)&(status[pilot]==0)]) for c,v in dist.items()}
    options={():None}
    for r in sorted(routes,key=lambda z:(float(z['length_m']),z['route'])):
        if float(r['length_m'])>length or float(r['ratio'])>ratio:continue
        ids=sorted(c for c in r['eligible'].split() if cover[c])
        for j in range(1,min(len(ids),budget)+1):
            for combo in itertools.combinations(ids,j):options.setdefault(combo,r)
    def union(ids):return set().union(*(cover[c] for c in ids))
    def gain(ids):return float(p[sorted(union(ids))].sum())
    if heur:
        ids=()
        for c in sorted(cand,key=lambda c:(-gain([c]),c)):
            more=tuple(sorted((*ids,c)))
            if more in options and gain(more)>gain(ids):ids=more
    else:
        ids=min(options,key=lambda x:(-gain(x),len(x),float(options[x]['length_m']) if x else 0,x))
    r=options[ids] or {}
    return dict(eligible=sum(len(k)==1 for k in options),selected=' '.join(ids),stops=len(ids),route=r.get('route',''),length_m=float(r.get('length_m',0)),excess_m=float(r.get('excess_m',0)),ratio=float(r.get('ratio',0)),gain=gain(ids),status='Ranked' if heur else 'Exact enumeration',sets=len(options),seconds=time.perf_counter()-start),union(ids)
thresholds=[]
for b,m in itertools.product(sorted({300,400,500,800,Bwalk}),sorted({600,800,1000,Mwalk})):
    anybus,linked,direct=state('bus',b),state('linked',b),state('metro',m)
    s=np.where((linked==1)|(direct==1),1,np.where((linked<0)|(direct<0),-1,0))
    if m==Mwalk and '--export' in sys.argv:
        dest=Path('results/validation')/f'bus_{b}'
        dest.mkdir(parents=True,exist_ok=True)
        with open(dest/'eligible.csv','w') as file:
            w=csv.writer(file)
            w.writerow(['cell_id','population','x','y','snap'])
            for i in np.flatnonzero((p>0)&(s==0)):
                w.writerow([cells[i]['cell_id'],p[i],*D[i],int(ok[i])])
    if (b,m)==(Bwalk,Mwalk):
        ref=s
        assert np.array_equal(s,col('combined_status'))
    row=dict(bus_m=b,metro_m=m)
    for area,v in [('city',pop),('pilot',p)]:
        for name,mask in [('bus',anybus==1),('direct',direct==1),('assisted',linked==1),('combined',s==1),('gap',s==0),('unknown',s<0)]:
            row[area+'_'+name]=v[mask].sum()
        row[area+'_pct']=100*v[s==1].sum()/v.sum()
    best,_=optimize(s,b,C['length'],C['ratio'])
    thresholds.append(dict(**row,**best))
if '--export' in sys.argv:sys.exit(0)
save('threshold_sensitivity',thresholds)
limits=[]
for length,ratio in itertools.product([3000,4000,4500,5000,6000,7500],[1.2,1.4,1.6,1.8]):
    result,_=optimize(ref,Bwalk,length,ratio)
    limits.append(dict(max_m=length,max_ratio=ratio,**result))
save('route_constraint_sensitivity',limits)
budgets=[]
covered={}
for method in ['heuristic','optimal']:
    prev=0
    for b in range(K+1):
        result,ids=optimize(ref,Bwalk,C['length'],C['ratio'],b,method=='heuristic')
        old=next(r for r in read('solutions') if r['method']==method and int(r['budget'])==b)
        gain=result['gain']
        assert abs(gain-float(old['gain']))<.001 and result['selected']==old['selected'] and result['route']==old['route']
        covered[method,b]=ids
        budgets.append(dict(method=method,budget=b,**result,baseline=B,population=N,unknown=U,covered=B+gain,remaining=G-gain,coverage_pct=100*(B+gain)/N,pp=100*gain/N,relative_pct=100*gain/B,gap_reduction_pct=100*gain/G if G else 0,marginal=gain-prev,feasibility='Desktop only' if ids else 'Existing',stage5_milp_s=old['milp_seconds']))
        prev=gain
save('intervention_budget_results',budgets)
save('scenario_comparison',[dict(budgets[0],method='baseline',status='Existing'),budgets[K],budgets[-1]])
wards=list(db.execute('select ward_uid,weighted_A,ward_name from ward_accessibility_statistics order by ward_uid'))
wi={r[0]:j for j,r in enumerate(wards)}
alloc=[(idx[k],wi[w],v) for k,w,v in db.execute('select cell_id,ward_uid,population from demand_ward_allocation where population>0') if cells[idx[k]]['W'] is not None and cells[idx[k]]['T'] is not None]
ii,jj,v=map(np.array,zip(*alloc))
mat=np.array([[cells[i][k] for k in 'WST'] for i in ii])
scores=[]
stability=[]
for name,weights in [('equal',[1/3]*3),('walking',[.6,.2,.2]),('service',[.2,.6,.2]),('transfer',[.2,.2,.6])]:
    assert abs(sum(weights)-1)<1e-10 and min(weights)>=0
    values=np.bincount(jj,weights=v*(mat@weights))/np.bincount(jj,weights=v)
    ranks=rankdata(values)
    if name=='equal':
        assert np.allclose(values,[r[1] for r in wards])
        base=ranks
    shortlist=read('pilot_ranking')
    winner=max((r for r in shortlist if int(r['eligible'])),key=lambda r:float(r['score'])+15*(float(r['A'])-values[wi[r['ward_uid']]]))
    stability.append(dict(scheme=name,W=weights[0],S=weights[1],T=weights[2],rho=spearmanr(base,ranks).statistic,lowest_37_retained=sum((base<=37)&(ranks<=37)),pilot=winner['ward'],pilot_rank=ranks[wi[uid]]))
    for j,r in enumerate(wards):
        scores.append(dict(scheme=name,ward_uid=r[0],ward=r[2],score=values[j],rank_low_first=ranks[j],change=ranks[j]-base[j]))
save('weight_sensitivity',scores)
save('rank_stability',stability)
save('persistent_low',[r for r in scores if r['scheme']=='equal' and max(z['rank_low_first'] for z in scores if z['ward_uid']==r['ward_uid'])<=37])
# Independent forward heap search, on the same OSM graph and snap model.
import heapq
def trace(a,targets,kind):
    A=walk.snap(np.array([a]),sn['demand'] if len(targets)>1 else sn['bus'])
    end=walk.snap(np.array(targets),sn['bus' if kind.startswith('bus ') else 'gate'])
    dest={}
    best=(np.inf,-1,None)
    for j,e in enumerate(end.edge):
        if e<0:continue
        delta=end.fraction[j]-A.fraction[0]
        if e==A.edge[0] and delta*walk.direction[e]>=0:
            best=min(best,(float(A.offset[0]+end.offset[j]+abs(delta)*walk.length[e]),j,-1))
        for node,cost in zip(walk.edges[e],[end.fraction[j],1-end.fraction[j]]):
            if (node==walk.edges[e,0] and walk.direction[e]>=0) or (node==walk.edges[e,1] and walk.direction[e]<=0) or cost<1e-10:
                dest.setdefault(node,[]).append((cost*walk.length[e]+end.offset[j],j))
    e=A.edge[0]
    assert e>=0
    q=[]
    for k,node in enumerate(walk.edges[e]):
        frac=abs(k-A.fraction[0])
        if (2*k-1)*walk.direction[e]>=0 or frac<1e-10:heapq.heappush(q,(frac*walk.length[e]+A.offset[0],node,-1))
    parent={}
    graph=walk.graph
    while q:
        cost,n,prev=heapq.heappop(q)
        if cost>best[0]:break
        if n in parent:continue
        parent[n]=prev
        for extra,j in dest.get(n,[]):best=min(best,(cost+extra,j,n))
        for h in range(graph.indptr[n],graph.indptr[n+1]):
            m=graph.indices[h]
            if m not in parent:heapq.heappush(q,(cost+graph.data[h],m,n))
    d,j,n=best
    assert j>=0
    path=[]
    while n!=-1:
        path.append(walk.xy[n])
        n=parent[n]
    def projection(s,k):
        return walk.start[s.edge[k]]+s.fraction[k]*walk.delta[s.edge[k]]
    line=ogr.Geometry(ogr.wkbLineString)
    for z in [a,projection(A,0),*path[::-1],projection(end,j),targets[j]]:line.AddPoint_2D(*z)
    assert abs(line.Length()-d)<.001
    return j,d,line,A.offset[0],end.offset[j]
srs=osr.SpatialReference()
srs.ImportFromEPSG(cfg['crs'])
srs.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
to=osr.SpatialReference()
to.ImportFromEPSG(4326)
to.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
tr=osr.CoordinateTransformation(srs,to)
def ll(z):return tr.TransformPoint(*z)[:2]
samples=[]
lines=[]
def sample(kind,label,a,target,ref_m,threshold,lookup=None):
    sid='V%02d'%(len(samples)+1)
    lon,lat=ll(a)
    row=dict(sample_id=sid,category=kind,origin=label,x=a[0],y=a[1],longitude=lon,latitude=lat,destination='',end_lon='',end_lat='',model_m='',limit_m='',recheck_m='',difference_m='',straight_m='',origin_snap='',end_snap='',expected='Check curb, visibility, crossing and vehicle clearance',outcome='NOT VERIFIED')
    if target is not None:
        j,d,line,so,se=trace(a,target,kind)
        end=target[j]
        x,y=ll(end)
        row.update(destination=lookup[j],end_lon=x,end_lat=y,model_m=ref_m,limit_m=threshold,recheck_m=d,difference_m=abs(ref_m-d),straight_m=np.linalg.norm(a-end),origin_snap=so,end_snap=se,expected='Within limit' if ref_m<=threshold else 'Over limit')
        assert abs(ref_m-d)<.001
        lines.append(line)
    samples.append(row)
ordered={}
for result in reversed(budgets):
    if result['route']:
        path=next(z for z in routes if z['route']==result['route'])
        for site in path['eligible'].split():
            if site in result['selected'].split():ordered[site]=True
for c in ordered:
    r=cand[c]
    sample('Feeder site',c,np.array([float(r['x']),float(r['y'])]),None,None,None)
gate={f['gate_id']:xy(f) for f in gates}
stop={f['stop_id']:xy(f) for f in bus}
road=np.load(P/'road_graph.npz')['xy']
for rid in sorted({r['route'] for r in budgets if r['route']}):
    r=next(z for z in routes if z['route']==rid)
    if any(z['origin']==str(r['terminal_node']) for z in samples):continue
    sample('Feeder transfer',str(r['terminal_node']),road[int(r['terminal_node'])],[gate[r['gate']]],float(r['transfer_m']),Twalk,[r['gate']])
for key in ['1CGGPbZL','QR5V6USf','6jpkVE30']:
    r=db.execute("select * from stage3_transfers where gate_id='KDNH_B' and stop_id=?",(key,)).fetchone()
    sample('Bus transfer',key,np.array(stop[key]),[gate['KDNH_B']],r['walk_m'],Twalk,['KDNH_B'])
for k,t,loc in [('bus',Bwalk,stop),('metro',Mwalk,gate)]:
    d=col(k+'_network_m')
    straight=col(k+'_straight_m')
    used=set()
    for category,mask in [('inside',d<=t),('outside',d>t),('detour',(straight<t)&(d>t))]:
        choices=[i for i in pilot if mask[i] and np.isfinite(d[i]) and i not in used]
        if not choices:continue
        i=min(choices,key=lambda i:abs(d[i]-t) if category!='detour' else straight[i]/d[i])
        used.add(i)
        sample(k+' '+category,cells[i]['cell_id'],D[i],list(loc.values()),d[i],t,list(loc))
save('validation_samples',samples)
checklist=[{k:r[k] for k in ['sample_id','category','origin','longitude','latitude','destination','end_lon','end_lat','expected','model_m','limit_m']}|dict(observed='',observed_access='',distance_m='',distance_method='',pedestrian_barriers='',boarding_suitability='',road_accessibility='',photo_ref='',date='',observer='',outcome='NOT VERIFIED',notes='') for r in samples]
save('field_verification_checklist',checklist)
out=ogr.GetDriverByName('GPKG').CreateDataSource(str(P/'Stage6.tmp.gpkg'))
add_layer(out,'validation_samples',ogr.wkbPoint,samples,[point((r['x'],r['y'])) for r in samples],srs)
add_layer(out,'walking_checks',ogr.wkbLineString,[r for r in samples if r['model_m']!=''],lines,srs)
changes=[dict(cell_id=cells[i]['cell_id'],population=p[i],baseline=int(ref[i]),heuristic=int(i in covered['heuristic',K]),optimized=int(i in covered['optimal',K])) for i in np.flatnonzero(p>0)]
add_layer(out,'scenario_demand',ogr.wkbPoint,changes,[point(D[idx[r['cell_id']]]) for r in changes],srs)
out=None
(P/'Stage6.tmp.gpkg').replace(P/'Stage6.gpkg')
patterns=[]
for key in ['1CGGPbZL','8NHmdlwo','6jpkVE30']:
    seen=set()
    for r in db.execute("""select w.*,r.direction_id as feed_direction from stage3_route_witnesses w join bmtc_routes r using(pattern_id)
        where w.station_id='KDNH' and alight_stop=? order by w.fid""",(key,)):
        if r['pattern_id'] in seen:continue
        seen.add(r['pattern_id'])
        seq=[z[0] for z in db.execute('select stop_id from bmtc_route_stop where pattern_id=? order by stop_order',(r['pattern_id'],))]
        assert r['board_order']<r['alight_order'] and r['direction_id']==r['feed_direction'] and seq[r['board_order']-1]==r['board_stop'] and seq[r['alight_order']-1]==key
        assert r['gate_id'] in gate and r['transfer_m']<=Twalk and r['max_shape_offset_m']<=cfg['shape_offset_m']
        patterns.append(dict(r))
        if len(seen)==4:break
save('pattern_checks',patterns)
quality={}
for name,fs in [('bus',bus),('stations',stations),('gates',gates),('wards',features('wards'))]:
    quality[name]=dict(count=len(fs),invalid=sum(not f.geometry().IsValid() for f in fs),duplicate_wkb=len(fs)-len({bytes(f.geometry().ExportToWkb()) for f in fs}))
for name,values in [('bus_snap',bs.offset),('gate_snap',gs.offset),('station_gate',np.array([np.linalg.norm(np.subtract(xy(f),xy(next(s for s in stations if s['station_id']==f['station_id'])))) for f in gates]))]:
    finite=values[np.isfinite(values)]
    quality[name]=dict(n=len(finite),median=float(np.median(finite)),p95=float(np.percentile(finite,95)),unmatched=len(values)-len(finite))
for name,qry in [('visits','select count(*) from bmtc_route_stop'),('missing_stops','select count(*) from bmtc_route_stop r left join bmtc_stops s using(stop_id) where s.stop_id is null'),('missing_patterns','select count(*) from bmtc_route_stop r left join bmtc_routes t using(pattern_id) where t.pattern_id is null'),('components','select count(distinct component) from pedestrian_nodes'),('largest_component','select count(*) from pedestrian_nodes group by component order by count(*) desc limit 1')]:
    quality[name]=db.execute(qry).fetchone()[0]
quality['area_delta_m2']=sum(f.geometry().GetArea() for f in features('wards'))-sum(f.geometry().GetArea() for f in features('study_area'))
quality['patterns']=len(patterns)
quality['paths']=len(lines)
quality['mean_abs_m']=float(np.mean([r['difference_m'] for r in samples if r['model_m']!='']))
quality['agreement_count']=sum((r['model_m']<=r['limit_m'])==(r['recheck_m']<=r['limit_m']) for r in samples if r['model_m']!='')
(R/'quality.json').write_text(json.dumps(quality,indent=2,default=int)+'\n')
print(quality)
