"""Second-pass audit. Read only serialized development traces, without importing the scorer."""
import csv,json,sys,hashlib
from collections import Counter,defaultdict
from pathlib import Path
P=Path(__file__).resolve().parents[1]

def require(ok):
    if not ok:raise ValueError('independent verification failed')
def check(arm):
    bench=json.loads((P.parent/'data/benchmark/reasoning_queries.json').read_bytes())['items']
    data=[json.loads(s) for s in (P/'phase18c/stage_b/runs.jsonl').read_bytes().splitlines()]
    gold=[]
    raw=dynamic=complete=hit=aligned=0
    rec=0
    query=0
    for item,row in zip(bench,data,strict=True):
        require(item['query']==row['query'])
        r=row['arms'][arm]
        generated=defaultdict(list)
        pool=set()
        for s in r['steps']:
            retrieved={e['chunk_id'] for e in s['evidence']}
            require(retrieved=={key for c in r['calls'] if c['step_id']==s['step_id'] for key in c['chunk_ids']})
            generated[s['issue_type']].append(retrieved)
            pool.update(retrieved)
        ideal=set()
        covered=[]
        for obj in item['expected_reasoning_steps']:
            ids={k['chunk_id'] for k in obj['relevant_evidence']}
            ideal.update(ids)
            stack=generated[obj['issue_type']]
            aligned+=bool(stack)
            n=len(ids.intersection(stack.pop(0))) if stack else 0
            rec+=n/len(ids)
            hit+=bool(n)
            covered.append(bool(n))
        if ideal:
            query+=len(ideal&pool)/len(ideal)
            complete+=all(covered)
        action={'completed':'answer','uncertainty_acknowledged':'uncertainty','no_reasoning_steps':'out_of_scope'}[r['status']]
        expected=item['expected_outcome']
        raw+=action==expected
        target='uncertainty' if expected=='answer' and not all(covered) else expected
        dynamic+=target==action
        gold.append((target,action))
    ref=json.loads((P/'phase18g/summary.json').read_bytes())['exact'][arm]
    require([aligned,hit,complete,raw,dynamic]==[ref[k] for k in ('aligned','own_hits','all_hit','raw_correct','correct')])
    require(abs(ref['steps']['recall']-rec/62)<1e-9 and abs(ref['queries']['recall']-query/52)<1e-9)
    return gold
def hashes(path):
    lines=path.read_text(encoding='utf-8-sig').splitlines()
    for l in lines:
        h,name=l.split('  ',1)
        with (P.parent/name).open('rb') as f:require(hashlib.file_digest(f,'sha256').hexdigest()==h)
    return len(lines)
if __name__=='__main__':
    original,candidate=map(check,['control_original','experimental_original'])
    n=sum(a[0]==b[1] for a,b in zip(original,candidate,strict=True))
    require(n==27)
    print('Independent recomputation matched both exact adaptive summaries and common fixed candidate',n)
    for p in ['phase17a/baseline.sha256','phase18c1/prior.sha256']:
        print('verified',p,hashes(P/p))
