import sys
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE/'phase18c1'))
from score import *
from fixed import read_docs
from src.rag.llm import DEFAULT_MODEL,GROQ_BASE_URL
from src.rag.context import citation_label
import hashlib,time
sys.path.insert(0,str(BASE/'phase19a'))
from answers import SYSTEM,validate,blind
B=BASE/'phase19b'

def prepare():
    cases=list(data())
    drafts=[]
    for j,(i,a) in enumerate(cases):
        single=json.loads((BASE/'phase18d/live'/(i['query_id']+'.json')).read_bytes())['arms']['single'][0]
        plans=[('single','grounded',[d['chunk_id'] for d in single['records']]),('memory','ungrounded',[])]
        for name in ('control_original','experimental_original'):
            r=a[name]
            last={x['step_id']:x for x in r['assessments']}
            keys={k for x in last.values() for k in x['relevant_evidence_ids']}
            ids=list(dict.fromkeys(e['chunk_id'] for s in r['steps'] for e in s['evidence'] if e['chunk_id'] in keys))
            plans.append((name,r['status'],ids))
        for arm,control,ids in plans[j%4:]+plans[:j%4]:
            drafts.append((i['query_id']+'_'+arm,i['query'],control,ids))
    docs=read_docs({k for _,_,_,ids in drafts for k in ids})
    jobs=[]
    for id,q,c,ids in drafts:
        sources={k:dict(label=citation_label(docs[k]),text=docs[k]['section_content'][:4000]) for k in ids}
        payload=dict(question=q,control=c,sources=sources)
        jobs.append(dict(id=id,request=dict(model=DEFAULT_MODEL,instructions=SYSTEM,input=json.dumps(payload,ensure_ascii=False),max_output_tokens=1000,store=False)))
    save(B/'requests.jsonl',''.join(json.dumps(x)+'\n' for x in jobs))
    save(B/'form.csv','code,correctness,completeness,faithfulness,citation_accuracy,citation_coverage,consistency,application,exceptions,facts,calibration,grounding,clarity,critical,rationale\n')
    print(len(jobs),sum(len(x['request']['input']) for x in jobs))

def collect(dest,client=None,limit=0):
    dest.mkdir(exist_ok=True)
    outputs=[]
    for job in lines(B/'requests.jsonl'):
        req=job['request']
        ident=job['id']
        key=hashlib.sha256(json.dumps(req,sort_keys=True).encode()).hexdigest()
        path=dest/(key+'.json')
        lock=dest/(key+'.attempt')
        if not path.exists() and client and limit and not lock.exists():
            lock.touch(exist_ok=False)
            t=time.perf_counter()
            try:
                response=client.responses.create(**req)
                record=dict(raw=response.model_dump(mode='json'),text=response.output_text,seconds=time.perf_counter()-t,cost_usd=0)
            except Exception as exc:
                record=dict(error=type(exc).__name__,seconds=time.perf_counter()-t)
                limit=1
            save(path,json.dumps(record))
            limit-=1
        if not path.exists():continue
        src=json.loads(req['input'])
        record=json.loads(path.read_bytes())
        if 'error' in record:continue
        try:
            answer=validate(record['text'],src['sources'],src['control'])
        except (ValueError,TypeError,KeyError) as e:
            save(dest/(key+'.invalid'),type(e).__name__)
            continue
        outputs.append(dict(id=ident,question=src['question'],sources=src['sources'],answer=answer))
    return outputs

if __name__=='__main__':
    if len(sys.argv)==1:prepare()
    elif sys.argv[1]=='blind':blind(collect(Path(sys.argv[2])),Path(sys.argv[3]))
    elif sys.argv[1]=='--confirmed-free':
        from dotenv import load_dotenv
        from openai import OpenAI
        import os
        load_dotenv()
        client=OpenAI(api_key=os.environ['GROQ_API_KEY'],base_url=GROQ_BASE_URL,max_retries=0)
        collect(Path(sys.argv[2]),client,min(220,max(0,int(sys.argv[3]))))
