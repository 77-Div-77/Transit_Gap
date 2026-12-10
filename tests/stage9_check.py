"""Run real Stage 5 under temporary configurations, preserving released files."""
import csv,json,sys,subprocess,tempfile,shutil
from pathlib import Path
def rows(p):return list(csv.DictReader(open(p)))
cfg=json.load(open('config/project.json'))
assert [cfg[k] for k in ('bus_m','metro_m','transfer_m','crs','max_stops')]==[400,800,400,32643,3]
R=Path('results/validation')
assert all(abs(float(r['delta']))<1e-5 for r in rows(R/'comparison.csv'))
assert [int(r['candidates']) for r in rows(R/'regeneration.csv')]==[38,36,34]
assert [int(r['matched_cells']) for r in rows(R/'snap_sensitivity.csv')]==[67922,74703,78742]
assert abs(sum(float(r['population']) for r in rows(R/'unresolved_accessibility_causes.csv') if r['type']=='first match')-1952089.04597)<.001
with tempfile.TemporaryDirectory() as tmp:
    t=Path(tmp)
    for k in ('scripts','src','data/processed','config'):
        shutil.copytree(k,t/k,ignore=shutil.ignore_patterns('*.gpkg','*.npz','*.tif','__pycache__'))
    for k in ['TransitGap.gpkg','Stage4.gpkg','pedestrian_graph.npz','road_graph.npz']:
        (t/'data/processed'/k).symlink_to(Path('data/processed',k).resolve())
    (t/'data/raw').symlink_to(Path('data/raw').resolve())
    for k,length,gain in [(2,7500,2044.88),(1,1,0),(0,7500,0)]:
        cfg['stage5']['length']=length
        cfg['max_stops']=k
        (t/'config/project.json').write_text(json.dumps(cfg))
        subprocess.run([sys.executable,'scripts/stage5.py'],cwd=t,check=True,stdout=subprocess.DEVNULL)
        out=rows(t/'results/stage5/solutions.csv')
        assert len(out)==2*(k+1) and abs(float(out[-2]['gain'])-gain)<.001
        if not gain:assert not out[-2]['selected']
print('Stage 9 passed')
