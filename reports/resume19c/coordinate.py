"""Coordinator-only utilities. No held-out examples, hosted inference or ratings included."""
import csv, json, hashlib, sys, argparse, datetime, re
from pathlib import Path
HERE=Path(__file__).resolve().parent
R=HERE.parent
sys.path[:0]=[str(R/'phase17d'),str(R/'phase20c')]
from review import categorical,check
from protocol import gate,KEYS

def questions():
    data=json.loads((R.parent/'data/benchmark/reasoning_queries.json').read_bytes())
    return {q['query_id']:q['query'] for q in data['items']}

def prompts():
    return {row['query']:' | '.join(x['question'] for x in row['questions']) for row in
            map(json.loads,(R/'phase18e/facts.jsonl').read_bytes().splitlines())}

FIELDS=['query_id','reviewer','date','action','materiality','supplied_facts','missing_or_disputed_facts',
        'minimum_question','authority_and_date','rationale']
CATS={'action':{'answer','clarify','uncertainty','out_of_scope'},
      'materiality':{'necessary','conditional','none','uncertain','out_of_scope'},
      'targeting':{'adequate','partial','unnecessary','missed','appropriate_silence','uncertain'}}
def layout(stage):
    if stage=='facts':return FIELDS,{'action','materiality'}
    if stage=='targeting':return ['query_id','reviewer','date','targeting','already_supplied','omitted','rationale'],{'targeting'}
    raise ValueError('stage')

def put(path,data):
    with path.open('x',encoding='utf8') as f:json.dump(data,f,ensure_ascii=False,indent=2)
def prepare():
    qs=questions()
    check(len(qs)==55 and qs.keys()==prompts().keys(),'questions')
    put(HERE/'questions.json',qs)
    put(HERE/'targeting.json',prompts())
    for stage in ('facts','targeting'):
        with (HERE/(stage+'.csv')).open('x',newline='',encoding='utf8') as f:
            fields,_=layout(stage)
            writer=csv.DictWriter(f,fieldnames=fields)
            writer.writeheader()
            writer.writerows({'query_id':q} for q in qs)
    put(HERE/'approval-template.json',{k:'' for k in KEYS})

def read(stage,path):
    fields,cats=layout(stage)
    rows={}
    with path.open(encoding='utf-8-sig',newline='') as f:
        reader=csv.DictReader(f,strict=True)
        check(reader.fieldnames==fields,'header')
        for r in reader:
            check(None not in r and all(v and v.strip()==v and '\x00' not in v for v in r.values()),'empty or malformed fields')
            q=r['query_id']
            check(q not in rows and all(r[k] in CATS[k] for k in cats),'key or vocabulary')
            check(re.fullmatch('[A-Za-z0-9][A-Za-z0-9_.-]{0,63}',r['reviewer']),'code')
            day=datetime.date.fromisoformat(r['date'])
            check(day.isoformat()==r['date'] and day<=datetime.date.today(),'date')
            rows[q]=r
    check(rows.keys()==questions().keys() and len({r['reviewer'] for r in rows.values()})==1,'incomplete sheet')
    return rows

def compare(stage,files):
    check(1<=len(files)<=3,'one sheet, pair or adjudicated triple required')
    forms=[read(stage,p) for p in files]
    check(len({next(iter(x.values()))['reviewer'].casefold() for x in forms})==len(forms),'reviewers must differ')
    result={'digests':[hashlib.sha256(p.read_bytes()).hexdigest() for p in files],'stage':stage,'rows':len(forms[0])}
    if len(files)>1:
        a,b=forms[:2]
        for k in sorted(layout(stage)[1]):
            result[k]=categorical([(a[q][k],b[q][k]) for q in a])
        result['review']={q:[k for k in layout(stage)[0][3:] if a[q][k]!=b[q][k]] for q in a}
    if len(files)==3:
        check(all(forms[2][q]['date']>=max(a[q]['date'],b[q]['date']) for q in a),'early adjudication')
        result['final']=forms[2]
    return result

def readiness(expected,actual):
    for bundle in (expected,actual):
        check(isinstance(bundle,dict) and set(bundle)==set(KEYS) and all(isinstance(x,str) and len(set(x))>1 for x in bundle.values()),'incomplete or placeholder')
    return gate(actual,expected)

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('operation',choices=['prepare','facts','targeting','preflight'])
    ap.add_argument('files',nargs='*',type=Path)
    ap.add_argument('--out',type=Path)
    args=ap.parse_args()
    if args.operation=='prepare':prepare()
    elif args.operation=='preflight':
        check(len(args.files)==2,'two digest registers only')
        readiness(*(json.loads(p.read_bytes()) for p in args.files))
        print('Metadata matched. No authorization, reservation or sealed data access.')
    else:
        check(args.out,'private destination required')
        put(args.out,compare(args.operation,args.files))
