"""Reconstruct coverage without spatial prefilter and audit paths from source arcs."""
import csv,itertools,json,os,sqlite3,sys
from pathlib import Path
import numpy as np
sys.path.insert(0,'.')
from src.network import Network
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from qgis.core import QgsProject,QgsApplication
def read(n):
    with open('results/stage5/'+n+'.csv') as f:return list(csv.DictReader(f))
p=Path('data/processed')
db=sqlite3.connect('file:data/processed/Stage5.gpkg?mode=ro',uri=True)
for t,n in [('old','TransitGap'),('base','Stage4')]:db.execute(f"attach 'file:data/processed/{n}.gpkg?mode=ro' as {t}")
def val(q):return db.execute(q).fetchone()[0]
assert val('pragma quick_check')=='ok'
assert val('select count(*) from gpkg_geometry_columns where srs_id=32643')==14
assert val('select count(*) from pilot_underserved_demand d join base.demand_accessibility_index a using(cell_id) where a.combined_status!=0')==0
D=read('demand')
weights={r['cell_id']:float(r['population']) for r in D}
assert len(D)==len(weights)==446 and min(weights.values())>0
assert abs(sum(weights.values())-val('select gap from pilot_area'))<.001
walk=Network(p/'pedestrian_graph.npz')
orig=walk.snap(np.array([[float(r['demand_x']),float(r['demand_y'])] for r in D]),75)
audit=read('candidate_audit')
cand={r['candidate']:int(r['node']) for r in audit if r['status']=='Desktop plausible'}
assert len(cand)+val('select count(*) from rejected_candidates')==len(audit)
G=np.load(p/'road_graph.npz')
X=G['xy']
matrix=read('coverage_matrix')
links={(r['candidate'],r['cell_id']):float(r['walk_m']) for r in matrix}
assert len(matrix)==len(links)
found={}
for c,n in cand.items():
    d=walk.distances_to(orig,walk.snap(X[[n]],45),400,local=False)
    found.update({(c,D[i]['cell_id']):d[i] for i in np.where(d<=400)[0]})
assert found.keys()==links.keys() and max(abs(found[k]-links[k]) for k in links)<.0001
cfg=json.load(open('config/project.json'))['stage5']
arcs={}
for u,v,l,d in db.execute('select u,v,length_m,direction from old.road_network'):
    if d>=0:arcs[u,v]=l
    if d<=0:arcs[v,u]=l
routes={}
for r in read('alternatives'):
    nodes=list(map(int,r['nodes'].split()))
    length=sum(arcs[a,b] for a,b in zip(nodes,nodes[1:]))
    assert len(set(nodes))==len(nodes) and abs(length-float(r['length_m']))<.001
    assert length<=cfg['length'] and length<=cfg['ratio']*np.linalg.norm(X[nodes[0]]-X[nodes[-1]])
    assert float(r['transfer_m'])<=400 and int(r['terminal_node'])==nodes[-1]
    assert db.execute("select 1 from old.stage3_transfers where station_id=? and gate_id=? and stop_id=? and status='connected'",(r['station_id'],r['gate'],r['stop_id'])).fetchone()
    routes[r['route']]=set(r['eligible'].split())
    assert routes[r['route']]=={c for c,n in cand.items() if n in nodes}
def covered(ids):return {k for c,k in found if c in ids}
def score(ids):return sum(weights[k] for k in covered(ids))
solutions=read('solutions')
for r in solutions:
    ids=set(r['selected'].split())
    b=int(r['budget'])
    assert len(ids)<=b<=3 and ids<=cand.keys()
    assert not ids or ids<=routes[r['route']]
    assert abs(score(ids)-float(r['gain']))<.0001
    if r['method']=='optimal':
        assert float(r['gap'])==0 and r['status']=='Optimal'
        best=max(score(set(t)) for j in range(b+1) for t in itertools.combinations(cand,j) if any(set(t)<=s for s in routes.values()))
        assert abs(best-score(ids))<.0001
        if b==3:final=covered(ids)
assert final=={r[0] for r in db.execute('select cell_id from newly_covered_population')}
assert set(weights)-final=={r[0] for r in db.execute('select cell_id from remaining_underserved_population')}
app=QgsApplication([],False)
app.initQgis()
project=QgsProject.instance()
assert project.read(str(Path('qgis/TransitGap_Stage5.qgz').absolute()))
assert all(l.isValid() for l in project.mapLayers().values())
assert len(list(Path('maps/stage5').glob('*.png')))==5
result=dict(passed=True,valid_layers=len(project.mapLayers()),demand=len(D),covered_cells=len(final),matrix_links=len(found),paths=len(routes),candidates=len(cand),audit=len(audit),new_population=sum(weights[k] for k in final),budgets_verified=[0,1,2,3])
Path('results/stage5/validation.json').write_text(json.dumps(result,indent=2)+'\n')
print(result)
