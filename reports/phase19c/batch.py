"""Versioned local schedule and single-worker free-only hosted execution."""
import argparse,time,os
from audit import *
from pipeline_v1 import request,evaluate,VERSION,CAP
from answers import blind,DIM
PILOT=('q001','q043','q048','q049')
def schedule(stage):
    if stage not in ('pilot','full'):raise ValueError('stage')
    rows=[]
    for j in jobs():
        q,arm=j['id'].split('_',1)
        if stage=='pilot' and q not in PILOT:continue
        src=json.loads(j['request']['input'])
        req=request(src)
        key=sha(json.dumps(req,ensure_ascii=False,separators=(',',':')).encode())
        rows.append(dict(id=j['id'],query=q,arm=arm,key=key,source=src,request=req))
    if len({r['id'] for r in rows})!=len(rows) or len(rows)!=(16 if stage=='pilot' else 220):raise ValueError('schedule')
    return rows

def lock(stage,rows):
    names=['audit.py','pipeline_v1.py','batch.py','DESIGN.md','../phase19a/answers.py','../phase19b/requests.jsonl']
    return dict(version=VERSION,stage=stage,files={k:sha((C/k).read_bytes()) for k in names},
      schedule=[(r['id'],r['key']) for r in rows],unique=len({r['key'] for r in rows}))

def state(folder,r):
    p=folder/(r['key']+'.json')
    if not p.exists():return dict(status='interrupted' if p.with_suffix('.attempt').exists() else 'unattempted')
    stored=json.loads(p.read_bytes())
    if stored['key']!=r['key']:raise ValueError('receipt')
    if 'error' in stored:return dict(status='api_error',error=stored['error'],seconds=stored['seconds'])
    raw=stored['raw']
    if raw['model']!=r['request']['model']:raise ValueError('model drift')
    choice=raw['choices'][0] if raw.get('choices') else {}
    msg=choice.get('message',{})
    finish='refusal' if msg.get('refusal') else choice.get('finish_reason')
    result=evaluate(msg.get('content'),finish,r['source'])
    return dict(status='returned',finish=finish,seconds=stored['seconds'],usage=raw.get('usage'),
                text=msg.get('content'),**result)

def passed(rows):
    return (len(rows)==16 and all(r.get('passed') and not r['repaired'] and r.get('usage') for r in rows)
        and {r['arm'] for r in rows if r.get('rendered',{}).get('outcome')=='answer'}==
            {'single','control_original','experimental_original','memory'})

def collect(stage):
    return [dict(id=r['id'],arm=r['arm'],key=r['key'],**state(C/stage,r)) for r in schedule(stage)]

def gate():
    pilot=collect('pilot')
    if not passed(pilot):raise ValueError('pilot has not passed')
    proof=lock('full',schedule('full'))
    proof['pilot']=sha(json.dumps(pilot,sort_keys=True).encode())
    proof['receipts']={r['key']:sha((C/'pilot'/(r['key']+'.json')).read_bytes()) for r in pilot}
    return proof

def check_lock(stage):
    rows=schedule(stage)
    if json.loads((C/'prospective.json').read_bytes())[stage]!=json.loads(json.dumps(lock(stage,rows))):
        raise ValueError('prospective lock mismatch')
    if stage=='full' and json.loads((C/'accepted.json').read_bytes())!=json.loads(json.dumps(gate())):
        raise ValueError('not frozen')
    return rows

def run(stage,free,requests,tokens):
    rows=check_lock(stage)
    folder=C/stage
    todo={r['key']:r for r in rows if state(folder,r)['status']=='unattempted'}
    if not todo:return
    if not free or requests<1 or tokens<10000:raise ValueError('free allowance required')
    if stage=='pilot' and (requests<len(todo) or tokens<100000):raise ValueError('pilot capacity')
    if stage=='pilot' and any(x['status'] in ('api_error','interrupted') for x in collect(stage)):
        raise ValueError('prior attempt requires reconciliation')
    from dotenv import load_dotenv
    from openai import OpenAI
    load_dotenv()
    client=OpenAI(api_key=os.environ['GROQ_API_KEY'],base_url='https://api.groq.com/openai/v1',max_retries=0,timeout=90)
    folder.mkdir(exist_ok=True)
    for k,r in todo.items():
        if requests<1 or tokens<10000:return
        (folder/(k+'.attempt')).touch(exist_ok=False)
        t=time.perf_counter()
        try:
            result=client.chat.completions.with_raw_response.create(**r['request'])
            data=result.parse().model_dump(mode='json')
            meta={h:v for h,v in result.headers.items() if h.startswith('x-ratelimit')}
            rec=dict(key=k,raw=data,seconds=time.perf_counter()-t,limits=meta,usd=0)
        except Exception as exc:
            rec=dict(key=k,error=type(exc).__name__,http=getattr(exc,'status_code',None),
                     retry_after=getattr(getattr(exc,'response',None),'headers',{}).get('retry-after'),seconds=time.perf_counter()-t)
        save(folder/(k+'.json'),rec)
        if 'error' in rec or not data.get('usage'):return
        requests=min(requests-1,int(meta.get('x-ratelimit-remaining-requests',requests)))
        tokens-=data['usage']['total_tokens']
        if requests>0:time.sleep(61)

def snapshot(stage,dest):
    rows=collect(stage)
    dest.mkdir()
    save(dest/'ledger.json',rows)
    summary={}
    outputs=[]
    for arm in sorted({r['arm'] for r in rows}):
        cases=[r for r in rows if r['arm']==arm]
        summary[arm]=dict(slots=len(cases),status=Counter(r['status'] for r in cases),
            checks={k:Counter(str(r.get(k)) for r in cases) for k in ('completed','parsed','repaired','fields','schema','citations','policy','passed','error')})
    distinct={r['key']:r for r in rows}.values()
    usage=[r['usage'] for r in distinct if r.get('usage')]
    summary['cost']=dict(attempts=sum(r['status']!='unattempted' for r in distinct),metered=len(usage),
        input=sum(r['prompt_tokens'] for r in usage),output=sum(r['completion_tokens'] for r in usage),
        reasoning=[(r.get('completion_tokens_details') or {}).get('reasoning_tokens') for r in usage],
        seconds=sum(r.get('seconds',0) for r in distinct),usd=0)
    save(dest/'metrics.json',summary)
    for r,job in zip(rows,schedule(stage),strict=True):
        if (r.get('text') or '').strip():
            src=job['source']
            outputs.append(dict(id=r['id'],question=src['question'],sources=src['sources'],answer=r.get('rendered',r['text'])))
    if outputs:blind(outputs,dest/'private')
    else:save(dest/'blank.csv',','.join(['code',*DIM,'critical','rationale'])+'\n')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('action',choices=['prepare','run','freeze','snapshot'])
    p.add_argument('--stage',choices=['pilot','full'],default='pilot')
    p.add_argument('--confirmed-free',action='store_true')
    p.add_argument('--requests',type=int,default=0)
    p.add_argument('--tokens',type=int,default=0)
    p.add_argument('--out',type=Path)
    a=p.parse_args()
    if a.action=='prepare':save(C/'prospective.json',{s:lock(s,schedule(s)) for s in ('pilot','full')})
    if a.action=='run':run(a.stage,a.confirmed_free,a.requests,a.tokens)
    if a.action=='freeze':
        check_lock('pilot')
        save(C/'accepted.json',gate())
    if a.action=='snapshot':snapshot(a.stage,a.out)
