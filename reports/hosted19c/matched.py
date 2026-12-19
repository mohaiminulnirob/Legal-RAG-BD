"""Count-only, within-question analysis. Preserve separate wire formats."""
from summary import *
def calculate(folder):
    with (folder/'assignments.csv').open() as f:
        a=list(csv.DictReader(f))
    with (B/'snapshot/ledger.csv').open() as f:
        b=[r for r in csv.DictReader(f) if r['query'] in PILOT]
    result={}
    for name,rows,identifier,state,success,cost,gen in [
      ('19B',b,'hash','provider','valid','input_tokens','output_tokens'),
      ('19C.1',a,'key','finish','passed','prompt','completion')]:
        if len(rows)!=16 or len({(r['query'],r['arm']) for r in rows})!=16:raise ValueError('pair coverage')
        groups={}
        for q in PILOT:
            sub=[r for r in rows if r['query']==q]
            groups[q]=dict(slots=len(sub),unique=len({r[identifier] for r in sub}),
                           returned=sum(bool(r[state]) for r in sub),
                           complete=sum(r[state] in ('completed','stop') for r in sub),
                           valid=sum(r[success]=='True' for r in sub))
        calls=list({r[identifier]:r for r in rows if r[state]}.values())
        latencies=[float(r['seconds']) for r in calls]
        if name=='19B':
            reasoning=[json.loads((B/'live'/(r['hash']+'.json')).read_bytes())['raw']['usage']['output_tokens_details'].get('reasoning_tokens') for r in calls]
        else:reasoning=[int(r['reasoning']) if r['reasoning'] else None for r in calls]
        result[name]=dict(by_question=groups,distinct_returned=len(calls),
            complete=sum(r[state] in ('completed','stop') for r in calls),
            valid=sum(r[success]=='True' for r in calls),input_tokens=sum(int(r[cost]) for r in calls),
            output_tokens=sum(int(r[gen]) for r in calls),reasoning_tokens=sum(reasoning) if all(x is not None for x in reasoning) else None,
            request_seconds=sum(latencies),median_seconds=median(latencies) if latencies else None)
    save(folder/'matched.json',result)
    print(result)
if __name__=='__main__':calculate(Path(sys.argv[1]))
