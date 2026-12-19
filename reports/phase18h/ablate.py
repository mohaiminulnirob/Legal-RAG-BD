import sys
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE/'phase18c1'))
from score import *
from compare import score,mean
from fixed import ROOT,read_docs,assess_step
from experimental import experimental_plan,build_reasoning_plan
from src.analysis.query_analyzer import analyze_query
from src.reasoning.schemas import StepStatus
from dataclasses import replace
from src.retrieval.bm25 import retrieval_text
H=BASE/'phase18h'

def static(query,arm,calls,docs):
    plan=(build_reasoning_plan if arm=='static14' else experimental_plan)(analyze_query(query))
    steps=[]
    actions=[]
    assessments=[]
    trace=[]
    for s,c in zip(plan.steps,calls,strict=True):
        check(s.retrieval_query==c['query'],'assignment')
        evidence=[]
        for record in c['records']:
            d=dict(docs[record['chunk_id']])
            if not record['bm25_rank']:
                d['section_content']=retrieval_text(d)
                d.pop('section_title',None)
            d.update(record)
            evidence.append(d)
        step=replace(s,status=StepStatus.RETRIEVAL_COMPLETE,evidence=tuple(evidence))
        verdict=assess_step(step).to_dict()
        assessments.append(verdict)
        steps.append(dict(step.to_dict(),evidence=c['records']))
        ok=verdict['status']=='supported' and all(x['action']=='continue' for x in actions if x['step_id'] in s.depends_on)
        actions.append(dict(step_id=s.step_id,action='continue' if ok else 'unresolved'))
        trace.append(dict(c,step_id=s.step_id,chunk_ids=[x['chunk_id'] for x in evidence]))
    status='no_reasoning_steps' if not steps else 'completed' if all(a['action']=='continue' for a in actions) else 'uncertainty_acknowledged'
    return dict(steps=steps,calls=trace,decisions=actions,assessments=assessments,status=status,planning_seconds=0,seconds=sum(c['seconds'] for c in calls))

def run():
    cases=list(data())
    jobs=[json.loads((BASE/'phase18d/live'/(i['query_id']+'.json')).read_bytes()) for i,a in cases]
    docs=read_docs({x['chunk_id'] for j in jobs for cs in j['arms'].values() for c in cs for x in c['records']})
    old=json.loads((ROOT/'data/benchmark/reasoning/results/phase16_comparison_corrected.json').read_bytes())['per_query']
    comparisons=[]
    paired=[]
    traces=[]
    for (i,a),job,b in zip(cases,jobs,old,strict=True):
        check(i['query']==job['query'] and i['query_id']==b['query_id'],'order')
        gold={e['chunk_id'] for s in i['expected_reasoning_steps'] for e in s['relevant_evidence']}
        arms={k:a[k] for k in ('control_original','experimental_original')}
        for name,cs in job['arms'].items():
            ids=[d['chunk_id'] for c in cs for d in c['records']]
            if name=='single':check(ids==b['baseline_evidence_ids'],'baseline drift')
            if name not in ('single','wide'):
                arms[name]=static(i['query'],name,cs,docs)
            comparisons.append(dict(query_id=i['query_id'],category=i['category'],arm=name,eligible=bool(gold),calls=len(cs),
                candidates=sum(c['candidate_k'] for c in cs),returned=len(ids),unique=len(set(ids)),seconds=sum(c['seconds'] for c in cs),**score(gold,ids)))
        paired.append((i,arms))
        traces.append(dict(query_id=i['query_id'],arms=arms))
    evaluate(H,paired)
    save(H/'paths.jsonl',''.join(json.dumps(t)+'\n' for t in traces))
    save(H/'retrieval.csv',csv_text(comparisons))
    for arm in jobs[0]['arms']:
        qs=[x for x in comparisons if x['arm']==arm and x['eligible']]
        print(arm,*[round(mean(x[k] for x in qs),4) for k in ('recall','precision','hit','candidates','returned')])

if __name__=='__main__':run()
