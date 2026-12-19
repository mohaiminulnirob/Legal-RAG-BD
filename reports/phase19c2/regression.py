"""Additional test suites. Historical test_gates requires its original empty runtime cache."""
import subprocess,sys,tempfile,shutil
from pathlib import Path
here=Path(__file__).resolve().parent
base=here.parent
def check(folder,name):
    p=subprocess.run([sys.executable,'-B','-X','utf8','-m','unittest','discover','-s',str(folder),'-v'],stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    if sys.argv[1:]==['log']:
        with (here/'regression'/(name+'.log')).open('xb') as f:f.write(p.stdout)
    print(name,p.stdout.decode('utf8')[-350:],flush=True)
    p.check_returncode()
with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp)
    for glob in ('phase19a/answers.py','phase19b/requests.jsonl','phase19b/live/*.json','phase19b/live/*.attempt','phase19b/snapshot/ledger.csv','phase19c/*.py','phase19c/DESIGN.md','phase19c/prospective.json','phase19c/failure_ledger.json'):
        for src in base.glob(glob):
            dst=root/src.relative_to(base)
            dst.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(src,dst)
    check(root/'phase19c','original_fixture')
for suite in ('resume19c','phase19c2'):check(base/suite,suite)
