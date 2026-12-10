import csv,json,os,sqlite3,sys
from pathlib import Path
from tempfile import TemporaryDirectory
sys.path.insert(0,'.')
from scripts.ingest_field import ingest
os.environ['QT_QPA_PLATFORM']='offscreen'
from qgis.core import QgsApplication,QgsProject
R=Path('results/stage6')
def rows(name,folder=R):
    with open(folder/(name+'.csv')) as f:return list(csv.DictReader(f))
def f(r,k):return float(r[k])
def close(a,b):assert abs(a-b)<.001,(a,b)
def grid(data,keys):
    return {tuple(f(r,k) for k in keys):r for r in data}
a=rows('scenario_comparison')
b=rows('intervention_budget_results')
h=grid(rows('threshold_sensitivity'),['bus_m','metro_m'])
l=grid(rows('route_constraint_sensitivity'),['max_m','max_ratio'])
assert set(h)=={(x,y) for x in [300,400,500,800] for y in [600,800,1000]}
assert len(l)==24 and len(a)==3 and len(b)==8
db=sqlite3.connect('file:data/processed/Stage6.gpkg?mode=ro',uri=True)
assert db.execute('pragma quick_check').fetchone()[0]=='ok'
assert db.execute('select count(*)-count(distinct cell_id) from scenario_demand').fetchone()[0]==0
for k,r in zip(['heuristic','optimized'],a[1:]):
    assert f(r,'budget')==3
    close(db.execute(f'select sum(population) from scenario_demand where {k}=1 and baseline=0').fetchone()[0],f(r,'gain'))
    assert not db.execute(f'select count(*) from scenario_demand where {k}=1 and baseline!=0').fetchone()[0]
for r in b+a:
    close(f(r,'covered')+f(r,'unknown')+f(r,'remaining'),f(a[0],'population'))
    close(f(r,'covered')-f(a[0],'covered'),f(r,'gain'))
    close(f(r,'pp'),100*f(r,'gain')/f(r,'population'))
    assert f(r,'stops')<=f(r,'budget')<=3
for j in range(4):
    assert b[j]['budget']==b[j+4]['budget'] and f(b[j],'gain')<=f(b[j+4],'gain')+.001
    if j:assert f(b[j+4],'gain')>=f(b[j+3],'gain')
catalog={r['route']:r for r in rows('alternatives',Path('results/stage5'))}
for r in [*l.values(),*h.values(),*b]:
    if not r['route']:continue
    route=catalog[r['route']]
    assert set(r['selected'].split())<=set(route['eligible'].split())
    assert f(route,'length_m')<=float(r.get('max_m',7500)) and f(route,'ratio')<=float(r.get('max_ratio',1.8)) and f(route,'transfer_m')<=400
    close(f(route,'length_m'),f(r,'length_m'))
for key,r in h.items():
    for area in ['city','pilot']:
        close(sum(f(r,area+'_'+k) for k in ['combined','gap','unknown']),6048447.28255 if area=='city' else f(a[0],'population'))
        for z,t in h.items():
            if z[0]>=key[0] and z[1]>=key[1]:assert f(t,area+'_combined')>=f(r,area+'_combined')-.001
for key,r in l.items():
    for z,t in l.items():
        if z[0]>=key[0] and z[1]>=key[1]:assert f(t,'gain')>=f(r,'gain')-.001
for r in [h[400,800],l[7500,1.8]]:close(f(r,'gain'),f(a[-1],'gain'))
weights=rows('weight_sensitivity')
for r in rows('rank_stability'):
    close(sum(f(r,k) for k in 'WST'),1)
    assert len({z['ward_uid'] for z in weights if z['scheme']==r['scheme'] and 0<=f(z,'score')<=1})==369
assert len(rows('validation_samples'))==14
with TemporaryDirectory() as temp:
    metrics=ingest(R/'field_verification_checklist.csv',Path(temp))
    assert metrics['verified']==0 and metrics['mae_m'] is None and metrics['agreement'] is None
    # One isolated synthetic unit fixture, never written to project results.
    fixture=rows('field_verification_checklist')[4]
    fixture.update(observer='unit test',date='2026-12-09',observed='test only',outcome='VERIFIED',distance_m=str(f(fixture,'model_m')+1),distance_method='measured',observed_access='yes')
    file=Path(temp)/'test.csv'
    with file.open('w') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(fixture))
        writer.writeheader()
        writer.writerow(fixture)
    test=ingest(file,Path(temp))
    assert test['verified']==1 and test['mae_m']==1 and test['agreement']==1
app=QgsApplication([],False)
app.initQgis()
project=QgsProject.instance()
assert project.read(str(Path('qgis/TransitGap_Stage6.qgz').absolute()))
assert len(project.mapLayers())==61 and all(x.isValid() for x in project.mapLayers().values())
assert len(list(Path('maps/stage6').glob('*.png')))==9
print('PASS | 61 layers, 3 scenarios, 8 budget rows, 12 threshold pairs, 24 route limits, 4 weights and field ingestion')
