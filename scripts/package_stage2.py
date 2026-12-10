from pathlib import Path
import zipfile

root = Path.cwd()
output = Path("../TransitGap_Stage2.zip")
temp = output.with_suffix(".tmp")
with zipfile.ZipFile(temp, "w", compresslevel=4) as bundle:
    for file in sorted(root.rglob("*")):
        if not file.is_file() or any(part in {'.git','GIS PROJECT','logs','node_modules','local_survey',"cache", "__pycache__"} for part in file.relative_to(root).parts):
            continue
        if file.name == "GIS PROJECT.zip" or file.name.endswith(("~","-wal","-shm","-journal")):
            continue
        compress = zipfile.ZIP_STORED if file.suffix in {".qgz",".zip",".npz",".png",".pdf"} else zipfile.ZIP_DEFLATED
        bundle.write(file, Path('TransitGap_Bengaluru')/file.relative_to(root), compress_type=compress)
    bundle.writestr("TransitGap_Bengaluru/screenshots/", "")
with zipfile.ZipFile(temp) as bundle:
    assert bundle.testzip() is None
    bundle.extractall("../stage2_relocation")
temp.replace(output)
