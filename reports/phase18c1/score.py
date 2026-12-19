"""Shared development scoring. No gold enters a treatment."""
from target import BASE
from fixed import json,BENCH,Path,check
from compare import evaluate_case,summary,csv_text,MODES,Counter
from collections import defaultdict

def lines(path):
    return list(map(json.loads,path.read_bytes().splitlines()))

def data():
    items=json.loads(BENCH.read_bytes())['items']
    a=lines(BASE/'phase18c/stage_b/runs.jsonl')
    b=lines(BASE/'phase18c1/live/runs.jsonl')
    for i,x,y in zip(items,a,b,strict=True):
        check(i['query_id']==x['query_id']==y['query_id'] and i['query']==x['query']==y['query'],'pair')
        yield i,{**x['arms'],**y['arms']}

def save(p,s):
    b=s.encode()
    if p.exists():
        check(p.read_bytes()==b,'drift '+str(p))
    else:
        with p.open('xb') as f:f.write(b)

def evaluate(dest,cases):
    groups=defaultdict(list)
    steps=defaultdict(list)
    ledger=[]
    detail=[]
    for item,arms in cases:
        for mode in MODES:
            ref=evaluate_case(item,arms['control_original'],mode)[0]['target']
            for name,r in arms.items():
                q,ss=evaluate_case(item,r,mode)
                decisions=r['decisions']
                supported={a['step_id'] for a in r['assessments'] if a['status']=='supported'}
                q.update(arm=name,mode=mode,category=item['category'],fixed=ref,fixed_ok=int(ref==q['predicted']),
                         unsupported=int(ref=='uncertainty' and q['predicted']=='answer'),
                         abstained=int(ref=='answer' and q['predicted']=='uncertainty'),
                         justified=int(ref==q['predicted']=='answer' and q['all_hit']),
                         early=int(q['executed']<q['planned']),continued=sum(d['action']=='continue' for d in decisions),
                         retries=q['calls']-q['executed'],retrieval=sum(c['seconds'] for c in r['calls']),
                         supported_miss=sum(s['reached'] and not s['hit'] and s['system_id'] in supported for s in ss),
                         withheld=sum(s['hit'] and s['system_id'] not in supported for s in ss))
                groups[mode,name].append(q)
                steps[mode,name].extend(ss)
                ledger.append(q)
                detail.extend(dict(s,mode=mode,arm=name) for s in ss)
    result={}
    for (mode,name),qs in groups.items():
        check(len({q['query_id'] for q in qs})==len(qs)==55,name)
        stats=summary(qs,steps[mode,name])
        for k in 'fixed_ok unsupported abstained justified early continued retries retrieval supported_miss withheld'.split():
            stats[k]=sum(q[k] for q in qs)
        for k in ('raw','fixed'):
            stats[k+'_matrix']=Counter(q[k]+'->'+q['predicted'] for q in qs)
        stats['hits_per_call']=stats['own_hits']/max(1,stats['calls'])
        result.setdefault(mode,{})[name]=stats
        if mode=='exact':
            print(name,*[stats[k] for k in 'calls candidates continued own_hits all_hit raw_correct correct fixed_ok supported_miss withheld'.split()])
    for file,content in [('summary.json',json.dumps(result,indent=2)),('queries.csv',csv_text(ledger)),('steps.csv',csv_text(detail))]:
        save(dest/file,content)

if __name__=='__main__':
    evaluate(BASE/'phase18c1',data())
