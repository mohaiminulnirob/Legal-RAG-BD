import sys
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE/'phase18c1'))
from score import *
from fixed import read_docs
A=BASE/'phase20a'
def project(steps):
    return [{k:s[k] for k in ('step_id','issue_type','objective','depends_on')} for s in steps]
if __name__=='__main__':
    first=[]
    second=[]
    form=[]
    facts=lines(BASE/'phase18e/facts.jsonl')
    for (i,arms),f in zip(data(),facts,strict=True):
        q=i['query_id']
        check(q==f['query'],'facts')
        r=arms['experimental_original']
        exp=project(i['expected_reasoning_steps'])
        first.append(dict(query_id=q,question=i['query'],expected=exp,generated=project(r['steps'])))
        for obj in exp:
            form.append(dict(query_id=q,expected_id=obj['step_id'],reviewer='',date='',independent_issues='',system_id='',relation='',confidence='',reason='',missing_or_extra=''))
        second.append(dict(query_id=q,question=i['query'],expected=i['expected_reasoning_steps'],generated=r['steps'],assessments=r['assessments'],facts=f,alternative=arms['experimental_target']))
    keys={e['chunk_id'] for r in second for s in r['expected']+r['generated']+r['alternative']['steps'] for e in s.get('evidence',s.get('relevant_evidence',[]))}
    save(A/'A.json',json.dumps(first,indent=2))
    save(A/'A.csv',csv_text(form))
    save(A/'B.json',json.dumps(dict(cases=second,documents=read_docs(keys)),indent=2))
