import sys
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE/'phase18c1'))
from score import *
from copy import deepcopy
D=BASE/'phase18d'

def truncate(run,policy):
    """Causal prefix only. Never substitute later evidence or synthesize new retrieval."""
    r=deepcopy(run)
    seen=set()
    for i,(c,d,a) in enumerate(zip(r['calls'],r['decisions'],r['assessments'],strict=True)):
        fresh=set(c['chunk_ids'])-seen
        seen.update(c['chunk_ids'])
        if d['action']!='retrieve_more':continue
        # Growth only when new records arrived and the unmet requirement can be matched.
        if policy=='bounded' and fresh and i<2 and d['retrieval_attempt']==0 and a['missing_requirements'] and 'relevant_legal_rule' not in a['missing_requirements']:
            continue
        d.update(action='acknowledge_uncertainty',reason_code='budget_'+policy)
        for k in ('calls','decisions','assessments','provenance'):
            r[k]=r[k][:i+1]
        r['status']='uncertainty_acknowledged'
        for s in r['steps']:
            records=[p for p in r['provenance'] if p['step_id']==s['step_id']]
            s['evidence']=records[-1]['records'] if records else []
            if not records:s['status']='pending'
        break
    # Partial replay cost only, no claim of live end-to-end latency.
    r['seconds']=sum(c['seconds'] for c in r['calls'])+r['planning_seconds']
    return r

def replay():
    for i,a in data():
        arms={}
        for p in ('control','experimental'):
            r=a[p+'_original']
            arms[p+'_original']=r
            for policy in ('once','bounded'):
                arms[p+'_'+policy]=truncate(r,policy)
        yield i,arms

if __name__=='__main__':
    evaluate(D,replay())
    info=[]
    for item,arms in replay():
        for arm,r in arms.items():
            gold={e['chunk_id'] for s in item['expected_reasoning_steps'] for e in s['relevant_evidence']}
            seen=set()
            for c,d in zip(r['calls'],r['decisions']):
                novel=set(c['chunk_ids'])-seen
                info.append(dict(query=item['query_id'],arm=arm,step=c['step_id'],k=c['top_k'],candidate=c['candidate_k'],novel=len(novel),new_hits=len(novel&gold),action=d['action']))
                seen.update(novel)
    save(D/'returns.csv',csv_text(info))
