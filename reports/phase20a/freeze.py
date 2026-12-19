"""Coordinator utility for a separate candidate release. Requires original private submissions."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from candidate import *
from review import sha
from workflow import build,write
from unittest.mock import patch
A=BASE/'phase20a'

def release(stage,version,files,prior=None):
    ctx=context()
    sheets=[load(stage,Path(path),ctx) for path in files]
    if stage=='B':
        check(prior is not None,'A must be locked')
    else:check(stage=='A' and prior is None,'stage')
    with patch('workflow.TRACE',A/(stage+'.json')):
        obj=build(stage,version,sheets,ctx,prior)
    return dict(system='phase18a_native',bundle=sha((BASE/'phase18c/stage_b/runs.jsonl').read_bytes()),release=obj)

def verify_a(path,digest,files):
    raw=path.read_bytes()
    check(sha(raw)==digest,'A digest')
    obj=json.loads(raw)
    check(obj==release('A',obj['release']['version'],files),'rebuild A')
    return obj['release']['mapping']

def rescore(links):
    from unittest.mock import patch
    by=defaultdict(dict)
    for link in links:
        if link['relation']=='equivalent':
            by[link['query_id']][link['expected_id']]=(link['system_id'],'adjudicated')
    rows=[]
    steps=[]
    for item,a in data():
        with patch('compare.align',return_value=by[item['query_id']]):
            q,s=evaluate_case(item,a['experimental_original'],'adjudicated')
        rows.append(q)
        steps.extend(s)
    return dict(summary=summary(rows,steps),queries=rows,steps=steps)
if __name__=='__main__':
    action,out,*args=sys.argv[1:]
    if action=='A':
        write(Path(out),release('A',args[0],args[1:]))
    elif action in ('B','score'):
        prior,digest,*rest=args
        links=verify_a(Path(prior),digest,rest[:3])
        if action=='score':
            write(Path(out),rescore(links))
        else:write(Path(out),release('B',rest[3],rest[4:],digest))
    else:raise ValueError('operation')
