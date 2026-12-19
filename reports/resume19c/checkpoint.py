"""Rebuild version-separated non-inference records and verify historical digests."""
import sys,csv,io,json,hashlib,datetime
from pathlib import Path
H=Path(__file__).resolve().parent
R=H.parent
ROOT=R.parent
C=R/'phase19c'
sys.path.insert(0,str(C))
from batch import schedule,collect,lock,save,passed
from verify import verify
from collections import Counter
def require(ok,why):
    if not ok:raise ValueError(why)
def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def historical():
    for p in [R/'phase17a/baseline.sha256',R/'phase18c1/prior.sha256',R/'phase20e/freeze.sha256',R/'phase20e/supplement.sha256']:
        verify(p)
    lines=(C/'phase19c.sha256').read_text().splitlines()
    for line in lines:
        sha,name=line.split('  ',1)
        f=ROOT/name if '/' in name else H/'history'/name
        require(digest(f)==sha,name)
    print(len(lines),'phase19c hashes OK')
def tables(dest):
    out=[]
    costs={}
    for stage in ('pilot','full'):
        jobs=schedule(stage)
        require(json.loads(json.dumps(lock(stage,jobs)))==json.loads((C/'prospective.json').read_bytes())[stage],stage+' drift')
        rows=collect(stage)
        if stage=='pilot':require({j['query'] for j in jobs}=={'q001','q043','q048','q049'},'pilot')
        for arm in sorted({r['arm'] for r in rows}):
            group=[r for r in rows if r['arm']==arm]
            a=dict(phase='19C.1',stage=stage,arm=arm,scheduled=len(group))
            for status in ('unattempted','interrupted','api_error','returned'):
                a[status]=sum(r['status']==status for r in group)
            for k in ('completed','schema','fields','citations','policy','repaired','passed'):
                measured=[r[k] for r in group if r.get(k) is not None]
                a[k]=str(sum(measured))+'/'+str(len(measured)) if measured else 'NA'
            out.append(a)
        distinct={r['key']:r for r in rows}
        usage=[r['usage'] for r in distinct.values() if r.get('usage')]
        costs[stage]=dict(distinct=len(distinct),states=Counter(r['status'] for r in distinct.values()),
            requests=sum(x['status']!='unattempted' for x in distinct.values()),metered=len(usage),
            input_tokens=sum(x['prompt_tokens'] for x in usage),output_tokens=sum(x['completion_tokens'] for x in usage),
            reasoning_tokens=[(x.get('completion_tokens_details') or {}).get('reasoning_tokens') for x in usage],
            seconds=sum(r.get('seconds',0) for r in distinct.values()),usd=0)
        if stage=='pilot':
            costs['gate']='blocked' if any(x['status']!='returned' for x in rows) else ('pass' if passed(rows) else 'fail')
    s=io.StringIO()
    writer=csv.DictWriter(s,fieldnames=list(out[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(out)
    save(dest/'evaluation.csv',s.getvalue())
    save(dest/'cost.json',costs)
def verify_current():
    for line in (H/'snapshot.sha256').read_text().splitlines():
        sha,name=line.split('  ',1)
        require(digest(ROOT/name)==sha,name)
    print('Current snapshot verified')
if __name__=='__main__':
    historical()
    if '--tables' in sys.argv:
        dest=Path(sys.argv[sys.argv.index('--tables')+1])
        dest.mkdir(exist_ok=True)
        tables(dest)
    if '--freeze' in sys.argv:
        paths=[p for p in H.rglob('*') if p.is_file() and p.name!='snapshot.sha256' and '__pycache__' not in p.parts]
        paths.extend(ROOT/p.name for p in (H/'history').glob('*.md'))
        with (H/'snapshot.sha256').open('x',encoding='utf8',newline='') as f:
            for p in sorted(paths):print(digest(p),p.relative_to(ROOT).as_posix(),sep='  ',file=f)
    if (H/'snapshot.sha256').exists():verify_current()
