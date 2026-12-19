"""Local verification only. Coordinator workspace required."""
from compare import *
from replay import replay
sys.path.insert(0,str(R/'hosted19c'))
from verify_hosted import verify_prior,digest
from dotenv import dotenv_values

def manifest(f,directory):
    lines=f.read_text().splitlines()
    for line in lines:
        h,k=line.split('  ',1)
        p=ROOT/k if '/' in k else directory/k
        require(digest(p)==h,k)
    print(f.parent.name,len(lines),'checksums verified')
def verify():
    verify_prior()
    manifest(R/'hosted19c/integrity.sha256',HERE/'history')
    require(json.loads((HERE/'offline.json').read_bytes())==replay(),'offline')
    rows,data,diag,packets=compile_results()
    require(closed(rows) and not (HERE/'accepted.json').exists(),'pilot')
    keys={r['key'] for r in rows if not r['local'] and r['error']!='unattempted'}
    for pattern in ('*.attempt','*.json'):
        require(keys=={p.stem for p in (HERE/'cache').glob(pattern)},'incomplete receipts')
    times=sorted([json.loads(p.read_bytes()) for p in (HERE/'cache').glob('*.json')],key=lambda r:r['start'])
    require(times[-1]['limits']['x-ratelimit-remaining-requests']=='0','quota')
    for a,b in zip(times,times[1:]):
        require((datetime.fromisoformat(b['start'])-datetime.fromisoformat(a['start'])).total_seconds()-a['seconds']>=60.9,'pacing')
    metrics,cost=aggregate(data)
    for name,expected in [('assignments',data),('comparison',metrics),('cost',cost)]:
        require((HERE/(name+'.csv')).read_bytes()==table(expected).encode(),name)
    require(json.loads((HERE/'provider_errors.json').read_bytes())==diag,'errors')
    with (HERE/'full_schedule.csv').open() as f:
        require(list(csv.DictReader(f))==[dict(id=j['id'],key=j['key'],local=str(j['local']),status='unattempted',reason='pilot_failed') for j in plan('full')],'full')
    dest=HERE/'pilot_snapshot'
    require(json.loads((dest/'ledger.json').read_bytes())==rows,'snapshot')
    for r in rows:
        if not r['passed']:continue
        c=r['canonical']
        out=r['rendered']
        for field in FIELDS:
            require(out.get(field,[])==[pt['text']+''.join(' ['+k+']' for k in pt['spans']) for pt in c[field]],'content')
        require(all(NOTES[k] in out['limitations'] for k in r['notes']),'lost caution')
    private=dest/'private'
    mask=json.loads((private/'PRIVATE.json').read_bytes())
    items={r['id']:{k:v for k,v in r.items() if k!='id'} for r in packets}
    seen=set()
    for label in 'AB':
        folder=private/label
        with (folder/'form.csv').open() as f:form=list(csv.DictReader(f))
        lines=lambda path:[json.loads(x) for x in (folder/path).read_bytes().splitlines()]
        covered=[]
        for x,y,z in zip(lines('answers.jsonl'),form,lines('span_index.jsonl'),strict=True):
            code=x.pop('code')
            require(code==y.pop('code')==z['code'] and code not in seen and not any(y.values()),'blank')
            seen.add(code)
            covered.append(mask[code])
            require(items[mask[code]]==x,'assignment')
            s=x['sources']
            require(z['spans']=={key:dict(chunk=k,label=s[k]['label'],start=a,end=b,excerpt=s[k]['text'][a:b]) for key,(k,a,b) in spans(s).items()},'span')
        require(sorted(covered)==sorted(items),'coverage')
    require(seen==set(mask),'mask')
    print(len(times),'attempts',len(items),'items per reviewer')
    f=HERE/'integrity.sha256'
    files=[p for p in HERE.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p!=f]
    files.extend(ROOT/p.name for p in (HERE/'history').glob('*.md'))
    secret=dotenv_values(ROOT/'.env',interpolate=False).get('GROQ_API_KEY')
    if secret:require(not any(secret.encode() in p.read_bytes() for p in files),'sensitive content')
    if sys.argv[1:]==['seal']:
        require(secret,'scan required')
        save(f,''.join(digest(p)+'  '+p.relative_to(ROOT).as_posix()+'\n' for p in sorted(files)))
    if f.exists():manifest(f,ROOT)
if __name__=='__main__':verify()
