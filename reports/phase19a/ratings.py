"""Coordinator-only analysis. Read completed forms privately, never infer missing ratings."""
import json,csv,sys
from collections import Counter,defaultdict
from pathlib import Path
from answers import DIM

def require(value,why):
    if not value:raise ValueError(why)

def form(path,blank,key):
    with blank.open(encoding='utf-8-sig',newline='') as f:
        codes={r['code'] for r in csv.DictReader(f)}
    result={}
    with path.open(encoding='utf-8-sig',newline='') as f:
        reader=csv.DictReader(f)
        require(reader.fieldnames==['code',*DIM,'critical','rationale'],'columns')
        for r in reader:
            require(r['code'] in codes and None not in r,'assignment')
            id=key[r['code']]
            require(id not in result,'duplicate')
            require(all(r[d] in ('0','1','2','NA') for d in DIM),'score')
            require(r['critical'] in ('0','1') and r['rationale'].strip(),'reason')
            result[id]=r
    require(len(result)==len(codes)>0,'incomplete')
    return result

def agreement(pairs):
    numeric=[(int(x),int(y)) for x,y in pairs if 'NA' not in (x,y)]
    n=len(numeric)
    if not n:return dict(scored=0,missing=len(pairs),linear_kappa=None)
    l,r=map(Counter,zip(*numeric))
    observed=sum(abs(x-y) for x,y in numeric)/n
    expected=sum(abs(x-y)*l[x]*r[y] for x in l for y in r)/n**2
    return dict(scored=n,missing=len(pairs)-n,linear_kappa=1-observed/expected if expected else None,
                exact=sum(x==y for x,y in numeric)/n)

def analyze(folder,left,right):
    key=json.loads((folder/'PRIVATE.json').read_bytes())
    a=form(left,folder/'A/form.csv',key)
    b=form(right,folder/'B/form.csv',key)
    require(a.keys()==b.keys(),'pairing')
    result={}
    for d in DIM+['critical']:
        result[d]=agreement([(a[k][d],b[k][d]) for k in a])
    result['review']={k:[d for d in DIM+['critical'] if a[k][d]!=b[k][d]] for k in a}
    result['distributions']={}
    for name,ratings in [('A',a),('B',b)]:
        dist=defaultdict(Counter)
        for k,item in ratings.items():
            arm=k.split('_',1)[1]
            for d in DIM+['critical']:dist[arm+'/'+d][item[d]]+=1
        result['distributions'][name]=dist
    return result
if __name__=='__main__':
    result=analyze(*map(Path,sys.argv[1:4]))
    with Path(sys.argv[4]).open('x',encoding='utf8') as f:json.dump(result,f,indent=2)
