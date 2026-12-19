"""The policy reports the requested retry (one-based). Preserve the zero-based failed arm."""
from budget import *
def corrected(r):
    copy=deepcopy(r)
    for d in copy['decisions']:
        d['retrieval_attempt']-=1
    result=truncate(copy,'bounded')
    for d in result['decisions']:
        d['retrieval_attempt']+=1
    return result

def variants():
    for i,a in replay():
        for p in ('control','experimental'):
            a[p+'_adaptive']=corrected(a[p+'_original'])
        yield i,a

if __name__=='__main__':
    dest=D/'corrected'
    dest.mkdir(exist_ok=True)
    evaluate(dest,variants())
    save(dest/'paths.jsonl',''.join(json.dumps((i['query_id'],a))+'\n' for i,a in variants()))
