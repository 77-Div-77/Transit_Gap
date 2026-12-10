"""Validate a portable extraction from inside its root directory."""
from pathlib import Path
import hashlib
p=Path('SHA256SUMS.txt')
count=0
for line in p.read_text().splitlines():
    expected,rel=line.split('  ',1)
    with Path(rel).open('rb') as source:
        assert hashlib.file_digest(source,'sha256').hexdigest()==expected,rel
    count+=1
print(f'PASS SHA-256 for {count} packaged files')
