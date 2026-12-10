"""Assemble final handover from the checked Stage 7 data archive and current release files."""
import hashlib
import sys
from pathlib import Path,PurePosixPath
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED,ZIP_STORED
from tempfile import NamedTemporaryFile

previous=Path(sys.argv[1]).resolve()
target=Path(sys.argv[2]).resolve()
prefix='TransitGap_Bengaluru/'
overlays=[Path('README.md')]
for folder in ['scripts','tests','docs','presentation','results']:
    for p in Path(folder).rglob('*'):
        if not p.is_file() or '__pycache__' in p.parts:continue
        if folder=='results' and not p.name.startswith('final_'):continue
        if p.name.endswith(('.ndjson','.pyc')):continue
        overlays.append(p)
with NamedTemporaryFile(dir=target.parent,delete=False) as tmp:
    working=Path(tmp.name)
try:
    checks=[]
    with ZipFile(previous) as src,ZipFile(working,'w',compression=ZIP_DEFLATED,compresslevel=5) as out:
        records={}
        for entry in src.infolist():
            rel=PurePosixPath(entry.filename.removeprefix(prefix))
            if entry.is_dir() or not entry.filename.startswith(prefix):continue
            if rel.parts[:3]==('data','raw','timetables'):continue
            if rel.name in {'Pasted text.txt','Pasted text(1).txt','Pasted text(3).txt','india.tif'}:continue
            # Full-resolution publication maps are kept. Older stage maps can be regenerated.
            if rel.parts[0]=='maps' and rel.parts[1] in {'stage4','stage5','stage6'} and rel.suffix=='.png':continue
            if rel.parts[:2]==('presentation','final'):rel=PurePosixPath('presentation',*rel.parts[2:])
            records[rel.as_posix()]=entry
        for p in overlays:records[p.as_posix()]=p
        if len(sys.argv)>3:records['maps/Stage7_Atlas.pdf']=Path(sys.argv[3]).resolve()
        for name,source in sorted(records.items()):
            compression=ZIP_STORED if PurePosixPath(name).suffix in {'.png','.pdf','.qgz','.zip','.pptx','.docx','.npz'} else ZIP_DEFLATED
            z=ZipInfo(prefix+name)
            z.compress_type=compression
            digest=hashlib.sha256()
            with (source.open('rb') if isinstance(source,Path) else src.open(source)) as origin,out.open(z,'w',force_zip64=True) as dest:
                for buf in iter(lambda:origin.read(1024*1024),b''):
                    digest.update(buf)
                    dest.write(buf)
            checks.append(digest.hexdigest()+'  '+name)
        out.writestr(prefix+'SHA256SUMS.txt','\n'.join(checks)+'\n')
    working.replace(target)
finally:
    working.unlink(missing_ok=True)
print(target,target.stat().st_size,len(checks))
