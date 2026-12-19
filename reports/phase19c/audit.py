"""Read-only multi-label diagnosis of the complete Phase 19B archive."""
import csv,hashlib,json,re,statistics,sys
from collections import Counter,defaultdict
from pathlib import Path
C=Path(__file__).resolve().parent
R=C.parent
B=R/'phase19b'
sys.path.insert(0,str(R/'phase19a'))
from answers import validate
FIELDS='information explanation conditions missing_facts limitations'.split()
REFERENCE=re.compile(r'\b(?:sec(?:tion)?\.?|article|act|ordinance)\s*\d|§|\bAct[,]? +(?:18|19|20)\d\d',re.I)
def sha(b):return hashlib.sha256(b).hexdigest()
def save(path,value):
    b=(value if isinstance(value,str) else json.dumps(value,indent=2,ensure_ascii=False)).encode()
    if path.exists():
        if path.read_bytes()!=b:raise ValueError('artifact drift '+str(path))
    else:
        with path.open('xb') as f:f.write(b)
def jobs():
    return [json.loads(x) for x in (B/'requests.jsonl').read_bytes().splitlines()]
def unique(pairs):
    d=dict(pairs)
    if len(d)!=len(pairs):raise ValueError('duplicate field')
    return d
def invalid(value):raise ValueError('nonfinite number')
def parse(text):
    return json.loads(text,object_pairs_hook=unique,parse_constant=invalid)
def diagnose(record,src):
    if 'error' in record:return dict(status='api_error',error=record['error'],seconds=record['seconds'])
    raw=record['raw']
    usage=raw['usage']
    n=usage['output_tokens']
    reasoning=usage['output_tokens_details']['reasoning_tokens']
    s=record['text']
    control=src['control']
    docs=src['sources']
    out=dict(status=raw['status'],control=control,model=raw['model'],effort=raw['reasoning']['effort'],
             cap=raw['max_output_tokens'],termination=(raw.get('incomplete_details') or {}).get('reason'),
             input=usage['input_tokens'],output=n,reasoning=reasoning,nonreasoning=n-reasoning,
             seconds=record['seconds'],chars=len(s),sources=len(docs),flags=[])
    flags=out['flags']
    if raw['status']!='completed':flags.append('provider_incomplete')
    try:validate(s,docs,control)
    except (ValueError,TypeError,KeyError) as e:out['original']=str(e) if not isinstance(e,json.JSONDecodeError) else 'invalid JSON or empty'
    else:out['original']='pass'
    try:x=parse(s)
    except (ValueError,TypeError):
        flags.append('malformed' if s.strip() else 'empty')
        out['wrapped']=s.strip().startswith('\x60\x60\x60')
        return out
    if not isinstance(x,dict):
        flags.append('not_object')
        return out
    required=set(FIELDS+['quotes','citations'])
    out['absent']=sorted(required-set(x))
    if out['absent']:flags.append('missing_keys')
    if set(x)-required:flags.append('extra_keys')
    if not all(type(x.get(k))==str for k in FIELDS):flags.append('field_type')
    if not str(x.get('limitations') or '').strip():flags.append('no_limits')
    body=' '.join(str(x.get(k,'')) for k in FIELDS)
    if REFERENCE.search(body):flags.append('prose_reference')
    if re.search('you (must|will win|are guilty)',body,re.I):flags.append('directive_pattern')
    prose_numbers=set(re.findall(r'\b(?:section|article|sec\.?)\s*(\d+[a-z]?)\b',body.lower()))
    available=set(re.findall(r'\b(?:section|article|sec\.?)\s*(\d+[a-z]?)\b',' '.join(d['label'] for d in docs.values()).lower()))
    if prose_numbers-available:flags.append('unlisted_number')
    if prose_numbers&available:flags.append('listed_number')
    substantive=any(str(x.get(k,'')).strip() for k in FIELDS[:3])
    if control in ('uncertainty_acknowledged','no_reasoning_steps','awaiting_clarification'):
        if str(x.get('information','')).strip():flags.append('terminal_information')
        if substantive:flags.append('terminal_nonempty')
    ids=x.get('citations')
    quotes=x.get('quotes')
    if not isinstance(ids,list) or not all(type(k)==str for k in ids) or not isinstance(quotes,dict):
        flags.append('citation_type')
        return out
    if set(ids)!=set(quotes) or len(set(ids))!=len(ids):flags.append('citation_keys')
    if substantive and control!='ungrounded' and not ids:flags.append('missing_citations')
    out['citation_count']=len(ids)
    checks=[]
    for k in ids:
        quote=quotes.get(k)
        if k not in docs:result='unknown_id'
        elif not isinstance(quote,str) or len(quote.strip())<12:result='missing_or_short'
        elif quote in docs[k]['text']:result='exact'
        elif ' '.join(quote.split()) in ' '.join(docs[k]['text'].split()):result='spacing'
        else:result='nonliteral'
        checks.append(result)
    out['quotes']=checks
    if any(k!='exact' for k in checks):flags.append('citation_defect')
    return out
def report():
    expected=defaultdict(list)
    payloads={}
    for job in jobs():
        req=job['request']
        key=sha(json.dumps(req,sort_keys=True).encode())
        expected[key].append(job['id'])
        payloads[key]=json.loads(req['input'])
    attempts={p.stem for p in (B/'live').glob('*.attempt')}
    if attempts!={p.stem for p in (B/'live').glob('*.json')} or not attempts<=expected.keys():raise ValueError('orphan')
    rows=[]
    originals={}
    for k,ids in expected.items():
        p=B/'live'/(k+'.json')
        r=diagnose(json.loads(p.read_bytes()),payloads[k]) if p.exists() else dict(status='unattempted')
        rows.append(dict(key=k,slots=ids,**r))
        originals[k]=r
    with (B/'snapshot/ledger.csv').open() as f:
        ledger=list(csv.DictReader(f))
    if len(ledger)!=220:raise ValueError('ledger')
    for r in ledger:
        x=originals[r['hash']]
        if r['query']+'_'+r['arm'] not in expected[r['hash']]:raise ValueError('pair')
        if 'original' in x and x['original']!=(r['reason'] or 'pass'):raise ValueError('legacy drift')
    result=dict(slots=len(ledger),distinct=len(rows),statuses=Counter(x['status'] for x in rows),
                quotes=Counter(z for x in rows for z in x.get('quotes',[])),
                first=Counter(x['original'] for x in rows if 'original' in x))
    for status in ['completed','incomplete']:
        subset=[x for x in rows if x['status']==status]
        result[status]=dict(flags=Counter(y for x in subset for y in x['flags']),
            terminations=Counter(str(x['termination']) for x in subset),
            token_totals={k:sum(x[k] for x in subset) for k in ('input','output','reasoning','nonreasoning')},
            medians={k:statistics.median(x[k] for x in subset) for k in ('input','output','reasoning','nonreasoning','seconds')},
            controls=Counter(x['control'] for x in subset),wrapped=sum(x.get('wrapped',False) for x in subset))
    save(C/'failure_ledger.json',rows)
    save(C/'failure_totals.json',result)
    return result
if __name__=='__main__':print(report())
