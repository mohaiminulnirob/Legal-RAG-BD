"""Stage A. Recover per-call snapshots, preserve all recorded decisions."""
import sys
import json
import mmap
import re
from pathlib import Path
from collections import Counter
from dataclasses import replace

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0]=[str(ROOT),str(HERE.parent/'phase18a'),str(HERE.parent/'phase17d')]
from run import digest,BENCH
from review import verify_manifest
from checker import assess
from src.reasoning.sufficiency import assess_step
from src.reasoning.schemas import ReasoningStep,IssueType,StepStatus
from src.retrieval.bm25 import retrieval_text,compact_record

FROZEN=HERE.parent/'phase18a/fresh/pairs.jsonl'
PLANS=('control','experimental')


def check(ok,why):
    if not ok:
        raise ValueError(why)


def read_docs(keys):
    result={}
    with (ROOT/'data/processed/legal_sections.json').open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as data:
        for m in re.finditer(rb'\n  \{\r?\n    "chunk_id": "([^"]+)"',data):
            k=m[1].decode()
            if k in keys:
                end=data.find(b'\n  }',m.end())
                check(k not in result and end>0,k)
                result[k]=compact_record(json.loads(data[m.start():end+4]))
    check(result.keys()==keys,'missing corpus records')
    return result


def snapshot(s,seen,depth,docs):
    records=[]
    for k in seen:
        ranks=next(x for x in s['evidence'] if x['chunk_id']==k)
        doc=docs[k].copy()
        for field in ('bm25_rank','dense_rank'):
            rank=ranks[field]
            if rank and rank<=depth:
                doc[field]=rank
        if 'bm25_rank' not in doc:
            doc['section_content']=retrieval_text(doc)
            doc.pop('section_title',None)
        records.append(doc)
    return ReasoningStep(s['step_id'],IssueType(s['issue_type']),s['objective'],s['retrieval_query'],
        tuple(s['required_evidence_types']),tuple(s['depends_on']),StepStatus.RETRIEVAL_COMPLETE,tuple(records))


def fixed():
    verify_manifest(HERE/'prior.sha256')
    verify_manifest(HERE.parent/'phase17a/baseline.sha256')
    pairs=list(map(json.loads,FROZEN.read_bytes().splitlines()))
    docs=read_docs({k for p in pairs for a in PLANS for c in p[a]['calls'] for k in c['chunk_ids']})
    rows=[]
    for pair in pairs:
        for a in PLANS:
            run=pair[a]
            by={s['step_id']:s for s in run['steps']}
            pools={}
            for i,(c,old,decision) in enumerate(zip(run['calls'],run['assessments'],run['decisions'],strict=True),1):
                sid=c['step_id']
                check(sid==old['step_id']==decision['step_id'],sid)
                pool=pools.setdefault(sid,{})
                pool.update(dict.fromkeys(c['chunk_ids']))
                step=snapshot(by[sid],pool,c['candidate_k'],docs)
                replay=assess_step(step).to_dict()
                alt=assess(step).to_dict()
                rows.append(dict(query_id=pair['query_id'],planner=a,step_id=sid,call=i,
                    final=not any(x['step_id']==sid for x in run['calls'][i:]),
                    issue=step.issue_type.value,objective=step.objective,requirements=step.required_evidence_types,
                    attached=list(pool),recorded=old,reconstructed=replay,alternative=alt,
                    frozen_action=decision['action']))
            for s in run['steps']:
                check(list(pools.get(s['step_id'],{}))==[e['chunk_id'] for e in s['evidence']],s['step_id'])
    return ''.join(json.dumps(r,sort_keys=True)+'\n' for r in rows)


if __name__=='__main__':
    text=fixed()
    dest=HERE/'stage_a.jsonl'
    if '--create' in sys.argv:
        with dest.open('xb') as f:
            f.write(text.encode())
    else:
        check(dest.read_bytes()==text.encode(),'stage A drift')
    rows=list(map(json.loads,text.splitlines()))
    for k in ('status','relevant_evidence_ids','missing_requirements','reason_codes'):
        print(k,'reconstruction mismatches',sum(r['recorded'][k]!=r['reconstructed'][k] for r in rows))
    print('Fixed assessments',len(rows))
