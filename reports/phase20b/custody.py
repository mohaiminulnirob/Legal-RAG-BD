"""Coordinator-side only. No question contents returned in error messages."""
from statistics import NormalDist
from math import ceil
import hashlib,json,re
from pathlib import Path
def size(effect,discordance,cluster=1,rho=0,loss=.1):
    if not (0<effect<=discordance<=1 and cluster>=1 and 0<=rho<=1 and 0<=loss<1):raise ValueError('parameters')
    z=NormalDist().inv_cdf
    return ceil((z(.975)+z(.8))**2*discordance/effect**2*(1+(cluster-1)*rho)/(1-loss))
def normalize(q):
    return ' '.join(re.findall(r'\w+',q.casefold()))
def shingles(q):
    s=normalize(q)
    return {s[i:i+4] for i in range(max(1,len(s)-3))}
def validate(rows,development,reserved):
    ids=set()
    seen=[shingles(x) for x in development]
    if not rows:raise ValueError('empty')
    for r in rows:
        if not all(r.get(k) for k in ('id','family','question','category','language','provenance','date','review_digest','alternatives','outcome')):raise ValueError('incomplete')
        if r['language']!='en' or r['outcome'] not in ('answer','uncertainty','clarify','out_of_scope') or r['id'] in ids or r['family'] in reserved:raise ValueError('scope or leakage')
        if not isinstance(r['facts'],list) or not isinstance(r['objectives'],list):raise ValueError('schema')
        if r['outcome']=='clarify' and not r['facts']:raise ValueError('facts')
        if r['outcome']=='answer' and not r['objectives']:raise ValueError('support')
        done=set()
        for s in r['objectives']:
            if not s['id'] or s['id'] in done or not set(s['depends_on'])<=done or not s['objective']:raise ValueError('graph')
            if r['outcome']=='answer' and (not s['groups'] or any(not isinstance(g,list) or not g for g in s['groups'])):raise ValueError('groups')
            done.add(s['id'])
        sh=shingles(r['question'])
        if any(len(sh&t)/len(sh|t)>=.75 for t in seen):raise ValueError('duplicate review required')
        seen.append(sh)
        ids.add(r['id'])
    return hashlib.sha256(json.dumps(rows,sort_keys=True).encode()).hexdigest()
if __name__=='__main__':
    for d in [.05,.1,.15]:
        print(d,size(d,.25),size(d,.25,2,.3))
