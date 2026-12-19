import sys
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE/'phase18c1'))
from score import *
import subprocess,re,os,datetime
from fixed import ROOT,verify_manifest
from audit import manifest
phases='18c1 18d 18e 18f 18g 18h 19a 19b 20a 20b 20c 20d 20e'.split()
prior=['tests']+['reports/phase'+k for k in ('17b','17c','17d','18a','18b','18c')]
def checkpoint(p,out):
    start=datetime.datetime.now(datetime.timezone.utc)
    suites=prior+['reports/phase'+k for k in phases[:phases.index(p)+1]]
    total=0
    with out.open('x',encoding='utf8') as f:
        print(start.isoformat(),file=f)
        for suite in suites:
            cmd=[sys.executable,'-B','-X','utf8','-m','unittest','discover','-s',suite,'-v']
            r=subprocess.run(cmd,cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,env=dict(os.environ,PYTHONHASHSEED='0'))
            s=r.stdout.decode('utf8',errors='replace')
            print(suite,s,file=f,flush=True)
            check(r.returncode==0,suite+' failed')
            n=int(re.search(r'Ran (\d+) tests?',s)[1])
            check(n>0,suite+' empty')
            total+=n
        for path in [BASE/'phase17a/baseline.sha256',BASE/'phase18c/prior.sha256',BASE/'phase18c1/prior.sha256']:
            verify_manifest(path)
            print('verified',path.relative_to(ROOT),len(path.read_text().splitlines()),file=f)
        print('total',total,file=f)
        print(p,total,flush=True)
if __name__=='__main__':
    dest=Path(sys.argv[1])
    dest.mkdir(exist_ok=True)
    for phase in sys.argv[2:] or phases:
        checkpoint(phase,dest/(phase+'.log'))
