"""Locked development schedules. Only requests with an exact compatible payload share a receipt."""
from control import *
from audit import jobs,save,sha,B
from collections import Counter
from datetime import datetime,timezone
import time,os
REPEAT=('q001','q043','q048','q049')
EXTRA=('q002','q050')
PILOT=REPEAT+EXTRA
def require(ok,why):
    if not ok:raise ValueError(why)
def key(value):return sha(json.dumps(value,ensure_ascii=False,sort_keys=True).encode())
def plan(stage):
    require(stage in ('pilot','full'),'phase')
    rows=[]
    for j in jobs():
        q,arm=j['id'].split('_',1)
        if stage=='pilot' and q not in PILOT:continue
        src=json.loads(j['request']['input'])
        t=task(src)
        local='local' in t
        rows.append(dict(id=j['id'],query=q,arm=arm,src=src,task=t,local=local,
                         key=key([VERSION,t,src] if local else [VERSION,t])))
    if stage=='pilot':rows.sort(key=lambda r:PILOT.index(r['query']))
    require(len({r['id'] for r in rows})==len(rows)==(24 if stage=='pilot' else 220),'count')
    return rows
def specification():
    paths=[HERE/p for p in ['DESIGN.md','control.py','study.py']]+[R/'phase19c'/p for p in ('audit.py','pipeline_v1.py')]+[R/'phase19a/answers.py',B/'requests.jsonl']
    out=dict(version=VERSION,model=MODEL,effort='low',temperature=0,cap=CAP,files={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in paths})
    for stage in ['pilot','full']:
        rows=plan(stage)
        out[stage]=dict(assigned=len(rows),hosted=len({r['key'] for r in rows if not r['local']}),
                        local=sum(r['local'] for r in rows),schedule=[[r['id'],r['key'],key(definition(r['task']))] for r in rows])
    return out
def locked():
    d=json.loads((HERE/'prospective.json').read_bytes())
    require(d['spec']==specification(),'freeze mismatch')
    return d
def receipt(row):
    if row['local']:return None
    p=HERE/'cache'/(row['key']+'.json')
    if p.exists():
        x=json.loads(p.read_bytes())
        require(x['key']==row['key'],'binding')
        return x
    if p.with_suffix('.attempt').exists():return dict(error='interrupted')
def results(stage):
    for j in plan(stage):
        x=receipt(j)
        d=examine(j['src'],x)
        if x:d.update(seconds=x.get('seconds'),usage=x.get('raw',{}).get('usage'),origin=x.get('stage'))
        yield dict(id=j['id'],query=j['query'],arm=j['arm'],key=j['key'],**d)
def decision(rows):
    if any(x.get('error') in ('unattempted','interrupted','RateLimitError','APITimeoutError','APIConnectionError') for x in rows):return 'blocked'
    if len(rows)!=24 or any(not r['passed'] or (not r['local'] and not r.get('usage')) for r in rows):return 'fail'
    if {r['arm'] for r in rows if r['action']=='answer'}!={'single','memory','control_original','experimental_original'}:return 'fail'
    return 'pass'
def gate():
    p=list(results('pilot'))
    require(decision(p)=='pass','pilot not accepted')
    return dict(protocol=key(locked()),pilot=key(p))
def execute(stage,budget):
    locked()
    if stage=='full':
        proof=gate()
        save(HERE/'accepted.json',proof)
    cache=HERE/'cache'
    cache.mkdir(exist_ok=True)
    todo={}
    seen=set()
    for j in plan(stage):
        if j['local'] or j['key'] in seen:continue
        seen.add(j['key'])
        rec=receipt(j)
        if rec:
            require('error' not in rec,'reconcile API failure before further use')
            budget-=rec['raw']['usage']['total_tokens']
        else:todo.setdefault(j['key'],j)
    if not todo:return
    from dotenv import dotenv_values
    from openai import OpenAI
    secret=dotenv_values(ROOT/'.env',interpolate=False)['GROQ_API_KEY']
    client=OpenAI(api_key=secret,base_url='https://api.groq.com/openai/v1',timeout=90,max_retries=0)
    for k,j in todo.items():
        if budget<10000:break
        (cache/(k+'.attempt')).touch(exist_ok=False)
        start=time.perf_counter()
        now=datetime.now(timezone.utc).isoformat()
        try:
            wire=client.chat.completions.with_raw_response.create(**j['task'])
            raw=wire.parse().model_dump(mode='json')
            headers={a:b for a,b in wire.headers.items() if a.startswith('x-ratelimit')}
            record=dict(raw=raw,limits=headers)
        except Exception as exc:
            record=dict(error=type(exc).__name__,status=getattr(exc,'status_code',None),
                        retry_after=getattr(getattr(exc,'response',None),'headers',{}).get('retry-after'))
        record.update(key=k,stage=stage,start=now,seconds=time.perf_counter()-start,usd=0)
        require(secret not in json.dumps(record),'sensitive data')
        save(cache/(k+'.json'),record)
        print(j['id'],record.get('error','received'),flush=True)
        if 'error' in record or not raw.get('usage'):return
        budget-=raw['usage']['total_tokens']
        if int(headers.get('x-ratelimit-remaining-requests','0'))<=0:return
        if k!=next(reversed(todo)):time.sleep(61)
if __name__=='__main__':
    if sys.argv[1:] == ['freeze']:
        require(not (HERE/'cache').exists(),'already started')
        save(HERE/'prospective.json',dict(timestamp=datetime.now(timezone.utc).isoformat(),spec=specification()))
    elif sys.argv[1:]==['verify']:locked()
    elif len(sys.argv)==4 and sys.argv[2]=='--confirmed-free':
        execute(sys.argv[1],int(sys.argv[3]))
    else:raise SystemExit('freeze or verify or STAGE --confirmed-free TOKEN_BUDGET')
