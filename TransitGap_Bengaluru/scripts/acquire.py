from pathlib import Path
import subprocess as sp,zipfile,hashlib,json,shutil,sys
cfg=json.load(open('config/project.json'));r=Path(cfg['raw']);cache=Path('cache');cache.mkdir(exist_ok=True)
sources=[('snarayanank2/bengaluru-votes','8fda40d06735977f6809b6f0fb2f6f030e640bd5','data/gba.geojson'),('Vonter/bmtc-gtfs',cfg['gtfs_commit'],'gtfs/bmtc.zip'),('Vonter/bmrcl-gtfs','b5c5a690bb2a3c9a7eb836119660cfee63e16e13','gtfs/bmrcl.zip')]
for repo,rev,f in sources:
 p=r/Path(f).name
 if not p.exists():
  dest=cache/repo.split('/')[1]
  sp.run(['git','init',str(dest)],check=True)
  sp.run(['git','-C',str(dest),'fetch','--depth=1','https://github.com/'+repo+'.git',rev],check=True)
  with p.with_suffix('.part').open('wb') as out:sp.run(['git','-C',str(dest),'show',rev+':'+f],stdout=out,check=True)
  p.with_suffix('.part').rename(p)
def unpack(z):
 with zipfile.ZipFile(z) as f:
  for m in f.infolist():
   if not m.is_dir() and not (cache/m.filename).exists():f.extract(m,cache)
snapshot=r/'Transit_Gap_GitHub.zip'
supplied=next(r.glob('planet*.gpkg'),None)
if snapshot.exists():
 unpack(snapshot)
 assert supplied is not None, "Add the attached BBBike GeoPackage to data/raw"
 checksum=next(cache.glob('GIS*/*/planet*/*/CHECKSUM.txt'))
 assert hashlib.file_digest(supplied.open('rb'),'md5').hexdigest()==checksum.read_text().split()[0]
 print(f"Verified attached BBBike GeoPackage against the GitHub checksum: {supplied.name}")
else:
 unpack(r/'GIS PROJECT.zip')
 unpack(next(cache.glob('GIS*/*/planet*zip')))
 osm=next(cache.glob('planet*/*.gpkg'))
 assert hashlib.file_digest(osm.open('rb'),'md5').hexdigest()==(osm.parent/'CHECKSUM.txt').read_text().split()[0]
 print('Verified legacy BBBike checksum')
