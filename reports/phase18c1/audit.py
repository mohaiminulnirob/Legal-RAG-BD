from target import BASE
from fixed import digest,verify_manifest,ROOT,sys
old=BASE/'phase18c1/prior.sha256'
def manifest(files):
    return ''.join(digest(p)+'  '+p.relative_to(ROOT).as_posix()+'\n' for p in sorted(files) if p.is_file() and '__pycache__' not in p.parts)
if __name__=='__main__':
    if '--init' in sys.argv:
        paths=[ROOT/l[66:] for l in (BASE/'phase18c/prior.sha256').read_text().splitlines()]
        with old.open('x',encoding='utf8',newline='') as f:
            f.write(manifest(paths+list((BASE/'phase18c').rglob('*'))))
    for p in [BASE/'phase17a/baseline.sha256',BASE/'phase18c/prior.sha256',old]:
        verify_manifest(p)
        print(p.name,len(p.read_text().splitlines()))
