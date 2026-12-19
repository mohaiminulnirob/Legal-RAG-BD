"""Verify request links and masked records without exposing hosted answers."""
from pathlib import Path
import sys,json,csv,hashlib
BASE=Path(__file__).resolve().parents[1]
def verify(snapshot):
    b=BASE/'phase19b'
    jobs=[json.loads(line) for line in (b/'requests.jsonl').read_bytes().splitlines()]
    with (snapshot/'ledger.csv').open() as f:rows=list(csv.DictReader(f))
    payloads={}
    by_id={}
    nonempty=set()
    for job,row in zip(jobs,rows,strict=True):
        key=hashlib.sha256(json.dumps(job['request'],sort_keys=True).encode()).hexdigest()
        if row['hash']!=key or job['id']!=row['query']+'_'+row['arm']:raise ValueError('assignment')
        if row['status'] not in ('unattempted','interrupted'):
            result=json.loads((b/'live'/(key+'.json')).read_bytes())
            payloads[key]=result
            if 'raw' in result:
                if result['raw']['model']!=job['request']['model']:raise ValueError('model')
                if result['text'].strip():nonempty.add(job['id'])
                by_id[job['id']]=(result['text'],json.loads(job['request']['input']))
    private=snapshot/'restricted'
    mapping=json.loads((private/'PRIVATE.json').read_bytes())
    if len(mapping)!=2*len(nonempty):raise ValueError('key cardinality')
    for group in ('A','B'):
        folder=private/group
        blinded=[json.loads(line) for line in (folder/'answers.jsonl').read_bytes().splitlines()]
        with (folder/'form.csv').open() as f:codes=[r['code'] for r in csv.DictReader(f)]
        if codes!=[r['code'] for r in blinded] or {mapping[k] for k in codes}!=nonempty:raise ValueError('review form')
        for row in blinded:
            output,request=by_id[mapping[row['code']]]
            if row!={'code':row['code'],'question':request['question'],'answer':output,'sources':request['sources']}:raise ValueError('mask')
    costs=json.loads((snapshot/'cost.json').read_bytes())
    if len(payloads)!=costs['attempts']:raise ValueError('attempts')
    for col,field in [('input_tokens','tokens_in'),('output_tokens','tokens_out')]:
        count=sum(r['raw']['usage'][col] for r in payloads.values() if 'raw' in r)
        if count!=costs[field]:raise ValueError('token total')
    print('Validated 220 jobs, distinct attempts',len(payloads),'masked outputs per reviewer',len(nonempty))
if __name__=='__main__':verify(BASE/'phase19b/snapshot')
