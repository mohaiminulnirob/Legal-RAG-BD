"""Verify the preserved 20E snapshot and the new version separately."""
from audit import *
from batch import check_lock
ROOT=R.parent
P=R/'phase20e'
def verify(p):
    lines=p.read_text(encoding='utf-8-sig').splitlines()
    for line in lines:
        code,k=line.split('  ',1)
        path=ROOT/k
        if p==P/'freeze.sha256' and '/' not in k and k.endswith('.md'):
            path=C/'history'/k
        with path.open('rb') as f:
            if hashlib.file_digest(f,'sha256').hexdigest()!=code:raise ValueError(k)
    print(p.relative_to(ROOT),len(lines),'verified')
if __name__=='__main__':
    for p in [R/'phase17a/baseline.sha256',R/'phase18c1/prior.sha256',P/'freeze.sha256',P/'supplement.sha256']:
        verify(p)
    check_lock('pilot')
    m=C/'phase19c.sha256'
    if '--freeze' in sys.argv:
        files=[p for p in C.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p!=m]
        files.extend(ROOT/p.name for p in (C/'history').glob('*.md'))
        with m.open('x',encoding='utf8',newline='') as out:
            for f in sorted(files):print(sha(f.read_bytes()),f.relative_to(ROOT).as_posix(),sep='  ',file=out)
    if m.exists():verify(m)
