import sys
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE/'phase18c1'))
from score import *
from copy import deepcopy
from time import perf_counter
def gate(run,pending=(),attempt=0):
    latest={a['step_id']:a for a in run['assessments']}
    resolved=set()
    log={}
    for step in run['steps']:
        sid=step['step_id']
        a=latest.get(sid)
        if not set(step['depends_on'])<=resolved:reason='dependency'
        elif not a or a['status']!='supported' or a['missing_requirements']:reason='document_gap'
        elif not any(e['chunk_id'] in a['relevant_evidence_ids'] and e.get('bm25_rank') and e.get('dense_rank') for e in step['evidence']):reason='no_joint_rank'
        else:
            resolved.add(sid)
            reason='document_supported'
        log[sid]=reason
    status=run['status']
    if status=='completed':
        if not log or len(resolved)!=len(log):status='uncertainty_acknowledged'
        elif pending:status='uncertainty_acknowledged' if attempt else 'awaiting_clarification'
    return dict(status=status,review=log,missing=list(pending),conditional_only=True)

if __name__=='__main__':
    pairs=[]
    audit=[]
    elapsed=0
    for i,a in data():
        r=a['control_original']
        t=perf_counter()
        decision=gate(r)
        elapsed+=perf_counter()-t
        pairs.append((i,dict(control_original=r,gate=dict(r,**decision))))
        audit.append(dict(query=i['query_id'],before=r['status'],**decision))
    evaluate(BASE/'phase18f',pairs)
    save(BASE/'phase18f/actions.json',json.dumps(audit,indent=2))
    print(elapsed)
