import sys
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE/'phase18c1'))
from score import *
from generate import B,hashlib,validate,blind
from answers import DIM
import re
def inspect(job,folder):
    req=job['request']
    key=hashlib.sha256(json.dumps(req,sort_keys=True).encode()).hexdigest()
    path=folder/(key+'.json')
    src=json.loads(req['input'])
    q,arm=job['id'].split('_',1)
    r=dict(query=q,arm=arm,hash=key,status='unattempted',provider='',seconds='',input_tokens='',output_tokens='',text=False,
           json_object=False,valid=False,citations=0,unknown=0,exact_quotes=0,prose_reference=False,information=False,reason='')
    if not path.exists():
        if path.with_suffix('.attempt').exists():r['status']='interrupted'
        return r,None
    stored=json.loads(path.read_bytes())
    r.update(seconds=stored['seconds'])
    if 'error' in stored:
        r.update(status='api_error',reason=stored['error'])
        return r,None
    raw=stored['raw']
    s=stored['text']
    r.update(status='rejected',provider=raw['status'],text=bool(s.strip()),
             input_tokens=raw['usage']['input_tokens'],output_tokens=raw['usage']['output_tokens'])
    try:
        x=json.loads(s)
        if type(x)!=dict:raise ValueError('not an object')
        r['json_object']=True
        ids=x.get('citations')
        if type(ids)==list:
            for k in ids:
                r['citations']+=1
                if type(k)!=str or k not in src['sources']:r['unknown']+=1
                elif type(x.get('quotes'))==dict:
                    quote=x['quotes'].get(k)
                    if type(quote)==str and len(quote.strip())>=12 and quote in src['sources'][k]['text']:r['exact_quotes']+=1
        r['information']=bool(str(x.get('information') or '').strip())
        r['prose_reference']=bool(re.search(r'(?i)\b(?:section|article)\s*\d|§',' '.join(str(x.get(k,'')) for k in ('information','explanation','conditions','missing_facts','limitations'))))
        validate(s,src['sources'],src['control'])
        if raw['status']!='completed':raise ValueError('incomplete')
        r.update(valid=True,status='accepted')
    except json.JSONDecodeError:r['reason']='invalid JSON or empty'
    except (TypeError,ValueError,KeyError) as e:r['reason']=str(e)[:80]
    # Blind all nonempty raw outputs, even invalid ones. Never distribute as advice.
    return r,dict(id=job['id'],question=src['question'],answer=s,sources=src['sources']) if r['text'] else None

def audit(out=None):
    rows=[]
    answers=[]
    unique={}
    for j in lines(B/'requests.jsonl'):
        r,a=inspect(j,B/'live')
        rows.append(r)
        unique[r['hash']]=r
        if a:answers.append(a)
    totals=dict(payloads=len(unique),attempts=sum(x['status']!='unattempted' for x in unique.values()),
        tokens_in=sum(x['input_tokens'] or 0 for x in unique.values()),tokens_out=sum(x['output_tokens'] or 0 for x in unique.values()),
        seconds=sum(x['seconds'] or 0 for x in unique.values()),usd=0,
        outcomes=Counter(x['status'] for x in unique.values()),provider=Counter(x['provider'] for x in unique.values()),
        rejected=Counter(x['reason'] for x in unique.values() if x['reason']))
    for field in ['provider','text','valid']:
        groups=Counter(x['query'] for x in rows if x[field])
        totals['paired_'+field]=sum(v==4 for v in groups.values())
    report=[]
    for arm in sorted(set(x['arm'] for x in rows)):
        sub=[x for x in rows if x['arm']==arm]
        report.append(dict(arm=arm,scheduled=len(sub),returned=sum(bool(x['provider']) for x in sub),
            completed=sum(x['provider']=='completed' for x in sub),**{k:sum(x[k] for x in sub) for k in ('text','json_object','valid','citations','unknown','exact_quotes','information','prose_reference')}))
    if out:
        out.mkdir()
        save(out/'ledger.csv',csv_text(rows))
        save(out/'technical.csv',csv_text(report))
        save(out/'cost.json',json.dumps(totals,indent=2))
        if answers:blind(answers,out/'restricted')
    print(totals)
    print(csv_text(report))
    return totals,rows
if __name__=='__main__':audit(Path(sys.argv[1]) if len(sys.argv)>1 else None)
