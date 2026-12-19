import sys
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE/'phase18c1'))
from score import *
from audit import manifest
from fixed import ROOT,verify_manifest,digest
from zipfile import ZipFile,ZIP_DEFLATED,ZipInfo
import re
E=BASE/'phase20e'
dirs=[BASE/('phase'+p) for p in '18c1 18d 18e 18f 18g 18h 19a 19b 20a 20b 20c 20d 20e'.split()]
def internal():
    for p in dirs:
        for f in p.rglob('*'):
            if f.is_file() and '__pycache__' not in f.parts and f.name not in ('freeze.sha256','supplement.zip','supplement.sha256'):
                yield f
    for name in ('requirements.txt','PROJECT_STATUS.md','MANUSCRIPT_READINESS.md','FINAL_RESEARCH_REPORT.md'):
        yield ROOT/name
def verify():
    for f in [BASE/'phase17a/baseline.sha256',BASE/'phase18c1/prior.sha256',E/'freeze.sha256',E/'supplement.sha256']:
        verify_manifest(f)
        print(f.name,len(f.read_text().splitlines()))
def supplement():
    files=[f for f in internal() if (f.suffix in ('.md','.py') or f.parent==E/'tables' or f.name in ('systems.json','requirements.txt')) and 'restricted' not in f.parts]
    for folder in BASE.iterdir():
        if folder.is_dir() and folder not in dirs:files.extend(folder.glob('*.py'))
    files.extend((ROOT/'src').rglob('*.py'))
    files.extend((ROOT/'tests').rglob('*.py'))
    path=E/'supplement.zip'
    with ZipFile(path,'x') as z:
        for f in sorted(set(files)):
            data=f.read_bytes()
            check(not re.search(rb'gsk_[A-Za-z0-9]{20,}|sk-[a-zA-Z0-9]{30,}',data),'secret scan')
            z.writestr(ZipInfo(f.relative_to(ROOT).as_posix()),data,compress_type=ZIP_DEFLATED)
    with ZipFile(path) as z:check(z.testzip() is None,'archive')
    save(E/'supplement.sha256',manifest([path]))
def links():
    broken=[]
    for f in internal():
        if f.suffix!='.md' or f.name=='PROJECT_STATUS.md':continue
        for x in re.findall(r'\]\(([^)]+)\)',f.read_text(encoding='utf8')):
            if '://' not in x and not (f.parent/x.split('#')[0]).exists():broken.append((str(f),x))
    check(not broken,broken)
if __name__=='__main__':
    if sys.argv[1]=='freeze':
        save(E/'freeze.sha256',manifest(list(internal())))
        supplement()
    links()
    verify()
