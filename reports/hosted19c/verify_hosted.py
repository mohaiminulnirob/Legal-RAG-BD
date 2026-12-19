"""Compare receipts and blinded packets locally without displaying private material."""
from pathlib import Path
import sys,json,csv,hashlib
HERE=Path(__file__).resolve().parent
R=HERE.parent
sys.path.insert(0,str(R/'resume19c'))
from checkpoint import historical,digest,require
from batch import C,collect,schedule,lock
from dotenv import dotenv_values

def verify_packets(dest,stage):
    rows=collect(stage)
    jobs=schedule(stage)
    require(json.loads((dest/'ledger.json').read_bytes())==rows,'ledger')
    outputs={r['id']:(r,j['source']) for r,j in zip(rows,jobs,strict=True) if (r.get('text') or '').strip()}
    if not outputs:
        require((dest/'blank.csv').exists(),'blank form')
        return
    directory=dest/'private'
    keys=json.loads((directory/'PRIVATE.json').read_bytes())
    require(len(keys)==2*len(outputs),'key count')
    used=set()
    for letter in 'AB':
        records=[json.loads(l) for l in (directory/letter/'answers.jsonl').read_bytes().splitlines()]
        with (directory/letter/'form.csv').open() as f:form=list(csv.DictReader(f))
        require(len(records)==len(form)==len(outputs),'record count')
        seen=set()
        for x,y in zip(records,form,strict=True):
            code=x['code']
            require(code not in used and y['code']==code and not any(v for k,v in y.items() if k!='code'),'form')
            used.add(code)
            case=keys[code]
            seen.add(case)
            r,s=outputs[case]
            require(x==dict(code=code,question=s['question'],answer=r.get('rendered',r['text']),sources=s['sources']),'assignment')
        require(seen==set(outputs),'coverage')
    print('Nonempty outputs per reviewer',len(outputs))

def verify_prior():
    historical()
    for line in (R/'resume19c/snapshot.sha256').read_text().splitlines():
        expected,k=line.split('  ',1)
        p=R.parent/k if '/' in k else HERE/'history'/k
        require(digest(p)==expected,k)
    for stage in ('pilot','full'):
        require(json.loads((C/'prospective.json').read_bytes())[stage]==json.loads(json.dumps(lock(stage,schedule(stage)))),'prospective drift')
    print('Resume manifest and both frozen schedules verified')

if __name__=='__main__':
    verify_prior()
    for stage in ('pilot','full'):
        dest=HERE/(stage+'_snapshot')
        if dest.exists():verify_packets(dest,stage)
    f=HERE/'integrity.sha256'
    if '--freeze' in sys.argv:
        files=[p for p in HERE.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p!=f]
        files.extend(R.parent/p.name for p in (HERE/'history').glob('*.md'))
        for stage in ('pilot','full'):
            files.extend((C/stage).glob('*.json'))
            files.extend((C/stage).glob('*.attempt'))
        if (C/'accepted.json').exists():files.append(C/'accepted.json')
        secret=dotenv_values(R.parent/'.env',interpolate=False)['GROQ_API_KEY'].encode()
        require(secret and not any(secret in p.read_bytes() for p in files),'sensitive material in output')
        with f.open('x',encoding='utf8',newline='') as out:
            for p in sorted(files):print(digest(p),p.relative_to(R.parent).as_posix(),sep='  ',file=out)
    if f.exists():
        for line in f.read_text().splitlines():
            sha,k=line.split('  ',1)
            require(digest(R.parent/k)==sha,k)
        print('Hosted checkpoint verified')
