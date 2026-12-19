"""Read-only paired technical analysis. No prompts, keys or generated claims in aggregates."""
import csv,sys,json,io
from collections import Counter
from statistics import mean,median
from pathlib import Path
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H.parent/'phase19c'))
from batch import collect,schedule,passed,save,PILOT,C,B,lock
from pipeline_v1 import FIELDS,decode,spans
def table(rows):
    f=io.StringIO()
    w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    return f.getvalue()

def summarize(stage,dest):
    jobs=schedule(stage)
    if json.loads((C/'prospective.json').read_bytes())[stage]!=json.loads(json.dumps(lock(stage,jobs))):raise ValueError('drift')
    results=collect(stage)
    dest.mkdir(exist_ok=True)
    with (B/'snapshot/ledger.csv').open() as f:
        old={r['query']+'_'+r['arm']:r for r in csv.DictReader(f)}
    details=[]
    for j,r in zip(jobs,results,strict=True):
        assert j['id']==r['id'] and j['key']==r['key']
        usage=r.get('usage') or {}
        rendered=r.get('rendered',{})
        src=j['source']
        control=src['control']
        refs=rendered.get('references',{})
        for key,v in refs.items():
            doc,a,b=spans(src['sources'])[key]
            assert v['chunk_id']==doc and v['quote']==src['sources'][doc]['text'][a:b] and v['label']==src['sources'][doc]['label']
        points=linked=0
        if r.get('schema'):
            obj,_=decode(r['text'],r['finish'])
            for f in FIELDS:
                for point in obj[f]:
                    if control=='ungrounded':continue
                    points+=1
                    linked+=int(bool(point['spans']) and all(x in spans(src['sources']) for x in point['spans']))
        hist=old[r['id']]
        d=dict(query=j['query'],arm=r['arm'],key=j['key'],control=control,state=r['status'],finish=r.get('finish'),
           **{k:r.get(k) for k in ('completed','fields','schema','policy','citations','repaired','passed','error')},
           disposition=rendered.get('outcome'),points=points,linked=linked,verified_spans=len(refs),
           prompt=usage.get('prompt_tokens'),completion=usage.get('completion_tokens'),
           reasoning=(usage.get('completion_tokens_details') or {}).get('reasoning_tokens'),seconds=r.get('seconds'),
           historical_status=hist['status'],historical_provider=hist['provider'],historical_valid=hist['valid'])
        details.append(d)
    save(dest/'assignments.csv',table(details))
    by=[]
    for arm in ('single','control_original','experimental_original','memory','all'):
        sub=[r for r in details if r['arm']==arm or arm=='all']
        both=[r for r in sub if r['state']=='returned' and r['historical_provider']]
        hist=[r for r in sub if r['historical_provider']]
        new=[r for r in sub if r['state']=='returned']
        row=dict(arm=arm,scheduled=len(sub),returned=len(new))
        for k in ('completed','fields','schema','policy','citations','repaired','passed'):
            measured=[x[k] for x in new if x[k] is not None]
            row[k]=f'{sum(measured)}/{len(measured)}' if measured else 'NA'
        row.update(answers=sum(r['disposition']=='answer' for r in sub),points=sum(r['points'] for r in sub),
            linked=sum(r['linked'] for r in sub),verified_spans=sum(r['verified_spans'] for r in sub),
            old_returned=len(hist),old_completed=sum(r['historical_provider']=='completed' for r in hist),
            old_valid=sum(r['historical_valid']=='True' for r in hist),paired=len(both),
            gained=sum(r['passed'] and r['historical_valid']!='True' for r in both),
            lost=sum(not r['passed'] and r['historical_valid']=='True' for r in both))
        by.append(row)
    save(dest/'comparison.csv',table(by))
    unique=list({d['key']:d for d in details}.values())
    received=[r for r in unique if r['state']=='returned']
    seconds=[r['seconds'] for r in unique if r['seconds'] is not None]
    cost=dict(states=Counter(r['state'] for r in unique),unique=len(unique),slots=len(details),
         gate=('blocked' if len(received)!=len(unique) else 'pass' if passed(results) else 'fail') if stage=='pilot' else 'not applicable',
         failures=Counter(r['error'] for r in unique if r['error']),seconds=sum(seconds),
         mean_seconds=mean(seconds) if seconds else None,median_seconds=median(seconds) if seconds else None,
         usd=0)
    for field in ('prompt','completion','reasoning'):
        known=[r[field] for r in received if r[field] is not None]
        cost[field]=sum(known) if len(known)==len(received) else None
        cost[field+'_metered']=len(known)
    save(dest/'usage.json',cost)
    print(cost)
    print(table(by))
if __name__=='__main__':summarize(sys.argv[1],Path(sys.argv[2]))
