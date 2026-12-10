"""Package a clean full coursework release after replay. Run in a private release copy."""
import hashlib,zipfile,json
from pathlib import Path
root=Path.cwd()
release='TransitGap_Bengaluru'
def digest(p):
    with p.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
def pack(name,items):
    path=root.parent/(release+'_'+name+'.zip')
    with zipfile.ZipFile(path,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=4) as z:
        for p in items:
            method=zipfile.ZIP_STORED if p.suffix in ['.png','.zip','.qgz','.pptx','.docx','.pdf','.npz'] else zipfile.ZIP_DEFLATED
            z.write(p,Path(release)/p if name=='Final' else p,compress_type=method)
    print(path.name,len(items),path.stat().st_size,digest(path),flush=True)
    if name=='Final':path.with_suffix('.sha256').write_text(digest(path)+'  '+path.name+'\n')
p=Path('presentation')
kit=[p/'TransitGap_Bengaluru.pptx',p/'TransitGap_Bengaluru.pdf',p/'SPEAKER_NOTES.md',Path('docs/TransitGap_Technical_Report.pdf'),Path('docs/DEMO_GUIDE.md'),Path('docs/demo_overview.png'),Path('demo/TransitGap.html'),Path('results/final_results.csv')]
kit+=sorted({Path(r['img']) for r in json.loads((p/'slides.json').read_text()) if r['img']})
pack('Presentation_Kit',kit)
manifest=Path('SHA256SUMS.txt')
files=sorted(p for p in Path('.').rglob('*') if p.is_file() and p!=manifest and not set(p.parts)&{'GIS PROJECT','cache','logs','__pycache__','local_survey','node_modules','.git'} and not p.name.endswith(('.pyc','.ndjson','~','-wal','-shm')))
manifest.write_text(''.join(f'{digest(p)}  {p}\n' for p in files))
pack('Final',files+[manifest])
