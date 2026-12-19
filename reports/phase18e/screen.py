import sys
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE/'phase18c1'))
from score import *
from facts import detect
from fixed import read_docs
from copy import deepcopy
from time import perf_counter
E=BASE/'phase18e'
def experiment():
    cases=list(data())
    docs=read_docs({k for i,a in cases for c in a['control_original']['calls'] for k in c['chunk_ids']})
    for i,a in cases:
        r=a['control_original']
        clone=deepcopy(r)
        texts={k:docs[k]['section_content'] for c in r['calls'] for k in c['chunk_ids']}
        t=perf_counter()
        screen=detect(i['query'],texts)
        if not r['steps']:screen['action']='out_of_scope'
        if any('conflicting_evidence_records' in x['reason_codes'] for x in r['assessments']):
            screen['action']='conflict'
        if screen['action']=='clarify':clone['status']='awaiting_clarification'
        clone['screen']=screen
        yield i,dict(control_original=r,screen=clone),perf_counter()-t
if __name__=='__main__':
    rows=list(experiment())
    evaluate(E,((i,a) for i,a,t in rows))
    save(E/'facts.jsonl',''.join(json.dumps(dict(query=i['query_id'],expected=i['required_user_facts'],**a['screen']['screen']))+'\n' for i,a,t in rows))
    print('seconds',sum(t for i,a,t in rows))
    for i,a,t in rows:
        x=a['screen']['screen']
        if x['questions'] or i['required_user_facts']:print(i['query_id'],i['expected_outcome'],[q['key'] for q in x['questions']])
