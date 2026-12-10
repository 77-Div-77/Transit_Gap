from pathlib import Path
import zipfile,sys
root=Path.cwd()
with zipfile.ZipFile('../TransitGap_Stage1.zip','w',allowZip64=True) as z:
 for p in sorted(root.rglob('*')):
  if {'.git','GIS PROJECT','node_modules','logs','local_survey'} & set(p.relative_to(root).parts):continue
  if "__pycache__" in p.parts or not p.is_file() or 'cache' in p.parts or p.name.endswith(('~','-shm','-wal')) or p.name=='india.tif':continue
  z.write(p,Path('TransitGap_Bengaluru')/p.relative_to(root),zipfile.ZIP_STORED if p.suffix in ('.zip','.npz','.qgz') else zipfile.ZIP_DEFLATED)
with zipfile.ZipFile('../TransitGap_Stage1.zip') as z:
 assert z.testzip() is None
 print(len(z.namelist()),'members CRC OK')
 z.extractall('../relocation')
