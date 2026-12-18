"""Offline, read-only SHA-256 verification. From any directory, run:
python path/to/Documentation/verify_checksums.py
"""
from pathlib import Path, PurePosixPath
import hashlib, sys
ROOT=Path(__file__).resolve().parents[1]
LIST=ROOT/'Documentation'/'Checksums.sha256'

def hash_file(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for chunk in iter(lambda:f.read(1048576),b''): h.update(chunk)
    return h.hexdigest()

def check():
    failures=0;seen=set();total=0
    for line in LIST.read_text(encoding='utf-8-sig').splitlines():
        if not line or line.startswith('#'):continue
        expected,name=line.split('  ',1)
        rel=PurePosixPath(name)
        if len(expected)!=64 or rel.is_absolute() or '..' in rel.parts or name in seen:
            raise ValueError('Malformed checksum entry: '+name)
        seen.add(name)
        path=(ROOT/name).resolve()
        if ROOT not in path.parents:raise ValueError('Outside project: '+name)
        if not path.is_file():
            print('MISSING',name);failures+=1;continue
        if expected.lower()!=hash_file(path):
            print('CHANGED',name);failures+=1
        total+=path.stat().st_size
    if not seen:raise ValueError('Empty checksum list')
    print('Files:',len(seen),'Bytes:',total,'Errors:',failures)
    return 1 if failures else 0

if __name__=='__main__':
    sys.exit(check())

