import sys
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE/'phase18c1'))
from score import *
from html import escape
import csv
from statistics import mean
from xml.etree import ElementTree
from fixed import ROOT
E=BASE/'phase20e'
def read(path):
    with path.open(encoding='utf8',newline='') as f:return list(csv.DictReader(f))
def plot(folder,name,title,note,rows,limit=100):
    height=145+42*len(rows)
    parts=[f'<svg xmlns="http://www.w3.org/2000/svg" width="930" height="{height}" viewBox="0 0 930 {height}" role="img"><title>{escape(title)}</title><rect width="100%" height="100%" fill="#fff"/>']
    def label(x,y,s,size=16,bold=400):
        parts.append(f'<text x="{x}" y="{y}" font-family="Arial,sans-serif" font-size="{size}" font-weight="{bold}" fill="#122e45">{escape(str(s))}</text>')
    label(24,34,title,23,700)
    label(24,62,note,15)
    for j,(text,v) in enumerate(rows):
        y=82+42*j
        label(24,y+19,text)
        for w,color in [(1,'#edf2f5'),(v/limit,'#166579' if j%2==0 else '#a64824')]:
            parts.append(f'<rect x="341" y="{y}" width="{w*475:.2f}" height="24" fill="{color}"/>')
        label(827,y+19,f'{v:.2f}' if isinstance(v,float) else v,16,600)
    label(24,height-18,'Legal-RAG-BD   /   English development data   /   Technical measures only',13)
    svg=''.join(parts)+'</svg>'
    ElementTree.fromstring(svg)
    save(folder/(name+'.svg'),svg)
def flow(folder,name,title,lines):
    parts=['<svg xmlns="http://www.w3.org/2000/svg" width="960" height="550" viewBox="0 0 960 550"><rect width="100%" height="100%" fill="white"/>',
           f'<text x="30" y="44" font-family="Arial" font-size="25" fill="#123048">{title}</text>']
    for j,(stage,note) in enumerate(lines):
        y=72+j*91
        parts.append(f'<rect x="28" y="{y}" width="900" height="65" rx="6" fill="#eaf3f5"/><text x="44" y="{y+38}" font-family="Arial" font-weight="bold" font-size="18" fill="#165066">{j+1}   {escape(stage)}</text><text x="320" y="{y+38}" font-family="Arial" font-size="16" fill="#122e45">{escape(note)}</text>')
        if j<4:parts.append(f'<path d="M 120 {y+65} v 22 m -5 -6 l 5 6 l 5 -6" stroke="#a64824" fill="none" stroke-width="2"/>')
    save(folder/(name+'.svg'),''.join(parts)+'</svg>')

def render(folder,technical=None):
    folder.mkdir(exist_ok=True)
    combined=[]
    for phase in ['18c1','18d/corrected','18e','18f','18h']:
        s=json.loads((BASE/('phase'+phase)/'summary.json').read_bytes())
        for mode,arms in s.items():
            for arm,m in arms.items():
                row=dict(phase=phase,mode=mode,arm=arm)
                for key in ['steps','queries']:
                    row.update({key+'_'+k:round(100*v,3) for k,v in m[key].items()})
                row.update({k:m[k] for k in 'planned executed aligned continued all_hit own_hits supported_miss withheld raw_correct correct fixed_ok justified unsupported abstained calls retries returned unique candidates retrieval seconds'.split()})
                combined.append(row)
    save(folder/'performance.csv',csv_text(combined))
    retrieval=json.loads((ROOT/'data/benchmark/results/aggregate_results.json').read_bytes())
    save(folder/'retrieval.csv',csv_text([dict(system=k,**v) for k,v in retrieval.items()]))
    plot(folder,'retrieval','Retrieval benchmark','Recall at five (%) across 36 questions',[(k,100*v['recall_at_5']) for k,v in retrieval.items()])
    exact=s['exact']
    plot(folder,'ablation','Exact step recall by routing strategy','Macro recall (%) over 62 expected objectives',[(k,100*v['steps']['recall']) for k,v in exact.items()])
    plot(folder,'coverage','Coverage under two alignment rules','Macro step recall (%) over 62 objectives. Compatible links remain provisional.',[(m+' / '+arm,100*s[m][arm]['steps']['recall']) for m in s for arm in ('control_original','experimental_original')])
    plot(folder,'cost','Search cost and evidence coverage','Step hits per 100 retrieval calls. Candidate totals in parentheses.',[(k+' ('+str(v['candidates'])+')',100*v['hits_per_call']) for k,v in exact.items()])
    q=read(BASE/'phase18h/retrieval.csv')
    totals=[]
    for a in ('single','wide','static14','static18','no_adaptation'):
        rows=[r for r in q if r['arm']==a and r['eligible']=='True']
        totals.append(dict(arm=a,n=len(rows),**{k:mean(float(r[k]) for r in rows) for k in ('recall','precision','hit','seconds','returned','candidates','unique','calls')}))
    save(folder/'budgets.csv',csv_text(totals))
    plot(folder,'comparison','Query-level evidence recall','Macro recall (%) over 52 annotated questions. Search budgets differ.',[(a['arm'],100*a['recall']) for a in totals]+[(a,100*exact[a]['queries']['recall']) for a in ('control_original','experimental_original')])
    categories=[r for r in read(BASE/'phase20d/categories.csv') if r['phase']=='18h' and r['mode']=='exact' and r['arm']=='experimental_original']
    plot(folder,'categories','Candidate by category','Raw outcome agreement (%). Small strata are descriptive.',[(x['category']+' (n='+x['n']+')',100*int(x['raw_correct'])/int(x['n'])) for x in categories])
    m=exact['experimental_original']
    plot(folder,'failures','Candidate raw outcome errors','Counts among 55 questions',[(k,v) for k,v in m['raw_matrix'].items() if len(set(k.split('->')))>1],10)
    data=json.loads((BASE/'phase18e/summary.json').read_bytes())['exact']
    plot(folder,'clarification','Clarification outcomes','Question counts. Six required, 49 other.',[(k+' / '+metric,v['raw_matrix'].get(metric,0)) for k,v in data.items() for metric in ('clarify->clarify','answer->clarify','clarify->answer')],7)
    matrices=[]
    for arm,x in exact.items():
        for key in ['raw_matrix','fixed_matrix']:
            for truth in ('answer','uncertainty','clarify','out_of_scope'):
                matrices.append(dict(arm=arm,reference=key,truth=truth,**{pred:x[key].get(truth+'->'+pred,0) for pred in ('answer','uncertainty','clarify','out_of_scope')}))
    save(folder/'matrices.csv',csv_text(matrices))
    matrix=['<svg xmlns="http://www.w3.org/2000/svg" width="950" height="500"><rect width="100%" height="100%" fill="white"/><g font-family="Arial" fill="#123048"><text x="22" y="38" font-size="22">Candidate decisions · expected rows and predicted columns</text>']
    names=['answer','uncertainty','clarify','out_of_scope']
    for i,d in enumerate(['expected']+names):
        for j,p in enumerate(['expected']+names):
            x=25+180*j
            y=75+78*i
            val=p if not i else d if not j else m['raw_matrix'].get(d+'->'+p,0)
            color=('#d2ece5' if i==j else '#fae2ce') if i*j and val else '#f1f4f6'
            matrix.append(f'<rect x="{x}" y="{y}" width="176" height="74" fill="{color}"/><text x="{x+88}" y="{y+44}" text-anchor="middle" font-size="18">{val}</text>')
    save(folder/'confusion.svg',''.join(matrix)+'</g></svg>')
    flow(folder,'architecture','Legal-RAG-BD  /  candidate architecture',[('Question','English query analysis and scope check'),('Planner','Repeated objectives, explicit dependencies'),('Hybrid retrieval','BM25 and BGE ranks fused by reciprocal rank'),('Evidence control','Per-step attribution, original assessment and native action policy'),('Response','Bounded context, terminal controls and citation audit')])
    flow(folder,'workflow','Adaptive execution  /  paths and bounds',[('Analyze','No objectives → out of scope. Otherwise enter first objective.'),('Retrieve and assess','Start at 5 / 20. Merge unique records for this step.'),('Choose action','Retry → 10 / 40 then 15 / 60. Pending fact → ask once.'),('Resume or terminate','Reply → reassess. Unresolved → uncertainty. Stop → exit.'),('Continue','Next objective → retrieve. No remaining step → completion.')])
    if technical:
        tech=read(technical/'technical.csv')
        plot(folder,'generation','Generation format checks','Number of scheduled slots with validator passes. No legal scoring.',[(r['arm'],int(r['valid'])) for r in tech],55)
if __name__=='__main__':render(E/'tables',Path(sys.argv[1]) if len(sys.argv)>1 else None)
