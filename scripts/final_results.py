"""Check spatial tables against exported results and publish exact figures."""
import csv,json,sqlite3
from collections import Counter
from pathlib import Path

def read(name):
    with open(f'results/{name}.csv') as f:return list(csv.DictReader(f))
def close(a,b):
    assert abs(float(a)-float(b))<.001,(a,b)
def db(name):
    return sqlite3.connect(f'file:data/processed/{name}.gpkg?mode=ro',uri=True)
def match(table,rows,key,columns):
    with db('Stage4') as con:
        data={r[0]:r[1:] for r in con.execute(f"select {key},{','.join(columns)} from {table}")}
    assert len(data)==len(rows)
    for r in rows:
        for k,v in zip(columns,data[r[key]]):
            if isinstance(v,(float,int)):close(v,r[k])
            else:assert (v or '')==r[k]
def typed(row):
    cleaned={}
    for k,v in row.items():
        try:cleaned[k]=int(v)
        except ValueError:
            try:cleaned[k]=float(v)
            except ValueError:cleaned[k]=v
    return cleaned

city=read('tables/city_statistics')[0]
wards=read('tables/ward_statistics')
corps=read('tables/corporation_statistics')
stations=read('tables/metro_station_statistics')
cols=['population','combined_pop','underserved_pop','combined_unknown_pop','weighted_A']
match('ward_accessibility_statistics',wards,'ward_uid',cols)
match('corporation_accessibility_statistics',corps,'corporation',cols)
match('weak_metro_connectivity',stations,'station_id',['screen','connected_stops','continuous_routes','nearest_confirmed_m'])
for col in cols[:4]:
    for c in corps:close(sum(float(w[col]) for w in wards if w['corporation']==c['corporation']),c[col])
    close(sum(float(c[col]) for c in corps),city[col])
close(sum(float(city[k]) for k in cols[1:4]),city['population'])
sc=read('stage6/scenario_comparison')
web=json.JSONDecoder().raw_decode(Path('demo/TransitGap.html').read_text().split('const data=',1)[1])[0]
assert web['stats']==sc
routes={r['route']:r for r in read('stage5/alternatives')}
with db('Stage6') as con:
    close(con.execute('select sum(population) from scenario_demand').fetchone()[0],sc[0]['population'])
    for row,col in zip(sc[1:],['heuristic','optimized']):
        close(con.execute(f'select sum(population) from scenario_demand where {col}=1 and baseline=0').fetchone()[0],row['gain'])
        old=next(z for z in read('stage5/solutions') if z['budget']=='3' and z['method']==row['method'])
        assert row['route']==old['route'] and row['selected']==old['selected']
        close(row['gain'],old['gain'])
        close(row['length_m'],routes[row['route']]['length_m'])
audit=json.loads(Path('results/validation/stage3_summary.json').read_text())
assert len(wards)==369 and len(stations)==audit['metro_stations']
with db('TransitGap') as con:
    stop_count=con.execute('select count(distinct stop_id) from bmtc_stops').fetchone()[0]
    lines=con.execute('select count(*) from metro_lines').fetchone()[0]
result=dict(definitions=dict(population='WorldPop 2025 persons apportioned by native pixel area fraction',coverage='Unique qualifying residents divided by all measured residents including unresolved access',city_route_count='Distinct boardable BMTC route IDs at stops in city wards',route_excess='Inbound road length minus straight chord in metres',thresholds='400 m bus, 800 m metro, 400 m transfer'),
    scope=dict(wards=len(wards),corporations=len(corps),feed_stop_ids=stop_count,active_stops_in_analysis=audit['analysed_bus_stops'],local_patterns=web['bus']['features'],metro_stations=len(stations),metro_line_features=lines),
    city=typed(city),corporations=list(map(typed,corps)),walking=list(map(typed,read('tables/stage3_coverage'))),
    priority_by_count=[typed(r) for r in sorted(wards,key=lambda r:int(r['rank_absolute']))[:5]],
    priority_by_share=[typed(r) for r in sorted(wards,key=lambda r:int(r['rank_percentage']))[:5]],
    station_screen=dict(Counter(r['screen'] for r in stations)),weak_stations=[typed(r) for r in stations if r['screen']=='Weak'],
    pilot=typed(read('stage5/pilot_ranking')[0]),scenarios=list(map(typed,sc)),
    selected_stops=[typed(r) for r in read('stage5/selected_stops') if r['budget']=='3' and r['method']=='optimal'],
    selected_routes=[typed({k:v for k,v in routes[s['route']].items() if k!='nodes'}) for s in sc[1:]],
    budgets=list(map(typed,read('stage6/intervention_budget_results'))),
    thresholds=list(map(typed,read('stage6/threshold_sensitivity'))),route_constraints=list(map(typed,read('stage6/route_constraint_sensitivity'))),
    weights=list(map(typed,read('stage6/rank_stability'))),
    validation=json.loads(Path('results/stage6/quality.json').read_text()),
    field=json.loads(Path('results/stage6/field/field_metrics.json').read_text()),
    uncertainties=['Unofficial GTFS and unverified frequency','Population estimates and fractional allocation','OSM gaps and snap uncertainty','Standalone inbound service and field approval pending'])
Path('results/final_results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
def flatten(value,path=''):
    if isinstance(value,dict):
        for k,v in value.items():yield from flatten(v,f'{path}.{k}' if path else k)
    elif isinstance(value,list):
        for i,v in enumerate(value):yield from flatten(v,f'{path}[{i}]')
    else:yield path,value
with open('results/final_results.csv','w',newline='') as f:
    writer=csv.writer(f,lineterminator='\n')
    writer.writerow(['metric_path','value'])
    writer.writerows(flatten(result))
print('PASS spatial counts, population totals, stations, solver and displayed scenarios')
