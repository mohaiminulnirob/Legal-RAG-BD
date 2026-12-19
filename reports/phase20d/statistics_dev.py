import sys
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE/'phase18c1'))
from score import *
"""Question-paired descriptive intervals. Shared evidence components as dependence sensitivity."""
import random,csv
from statistics import mean
from math import comb
D=BASE/'phase20d'
def table(p):
    with p.open(encoding='utf8',newline='') as f:return list(csv.DictReader(f))
def components(items):
    family={}
    for i in items:
        q=i['query_id']
        g={e['chunk_id'] for s in i['expected_reasoning_steps'] for e in s['relevant_evidence']}
        overlap=[k for k,(keys,members) in family.items() if g&keys]
        ids=[q]
        for k in overlap:
            keys,old=family.pop(k)
            g.update(keys)
            ids.extend(old)
        family[q]=(g,ids)
    return [ids for g,ids in family.values()]

def interval(pairs,groups,n=3000):
    rng=random.Random(1912)
    parts=[(sum(pairs[k][0] for k in g),sum(pairs[k][1] for k in g)) for g in groups]
    point=sum(x for x,y in parts)/sum(y for x,y in parts)
    sims=[]
    for _ in range(n):
        chosen=rng.choices(parts,k=len(groups))
        denom=sum(y for x,y in chosen)
        if denom:sims.append(sum(x for x,y in chosen)/denom)
    sims.sort()
    return point,sims[int(len(sims)*.025)],sims[int(len(sims)*.975)]
def discordance(gains,losses):
    n=gains+losses
    return min(1,2*sum(comb(n,k) for k in range(min(gains,losses)+1))/2**n)
def run():
    items=json.loads(BENCH.read_bytes())['items']
    family=components(items)
    contrasts=[]
    cats=[]
    costs=[]
    for phase in ['18c1','18d/corrected','18e','18f','18h']:
        p=BASE/('phase'+phase)
        rows=table(p/'queries.csv')
        steps=table(p/'steps.csv')
        for mode in ('exact','compatible'):
            arms=defaultdict(dict)
            for r in rows:
                if r['mode']==mode:arms[r['arm']][r['query_id']]=r
            metrics=defaultdict(float)
            for s in steps:
                if s['mode']==mode:metrics[s['arm'],s['query_id']]+=float(s['recall'])
            for name,qs in arms.items():
                vals=list(qs.values())
                for cat in sorted({q['category'] for q in vals}):
                    sub=[q for q in vals if q['category']==cat]
                    cats.append(dict(phase=phase,arm=name,mode=mode,category=cat,n=len(sub),**{k:sum(int(q[k]) for q in sub) for k in ['expected','own_hits','raw_correct','correct','fixed_ok','calls']}))
                if name=='control_original':continue
                base='experimental_original' if name.startswith('experimental_') and name!='experimental_original' else 'control_original'
                ref=arms[base]
                for key in ['raw_correct','correct','fixed_ok','all_hit','own_hits','step_recall','recall','calls','candidates']:
                    def value(q):
                        if key=='step_recall':return metrics[q['arm'],q['query_id']]
                        if key=='all_hit':return int(q[key]=='True')
                        return float(q[key])
                    pairs={k:(value(q)-value(ref[k]),int(q['expected']) if key in ('own_hits','step_recall') else int(int(q['expected'])>0) if key in ('recall','all_hit') else 1) for k,q in qs.items()}
                    groups=family if phase=='18h' and name=='experimental_original' else []
                    gain=sum(x>0 for x,y in pairs.values())
                    loss=sum(x<0 for x,y in pairs.values())
                    delta,lo,hi=interval(pairs,[[k] for k in qs],3000 if groups else 1000)
                    contrasts.append(dict(phase=phase,mode=mode,arm=name,reference=base,metric=key,delta=delta,lower=lo,upper=hi,
                        increased=gain,decreased=loss,shared_evidence_clusters=len(groups) or '',cluster_interval=interval(pairs,groups)[1:] if groups else '',
                        exact_discordance_tail=discordance(gain,loss) if key in ('all_hit','raw_correct','correct','fixed_ok') else ''))
    save(D/'contrasts.csv',csv_text(contrasts))
    save(D/'categories.csv',csv_text(cats))
    save(D/'clusters.json',json.dumps(family))
    for r in contrasts:
        if r['cluster_interval'] and r['mode']=='exact':print(r['metric'],*[round(r[k],4) for k in ['delta','lower','upper']],r['increased'],r['decreased'])
if __name__=='__main__':run()
