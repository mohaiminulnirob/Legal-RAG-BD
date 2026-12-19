"""Post hoc failure descriptions and paired contrasts. No change to validator or dispositions."""
from summary import *
from pipeline_v1 import unsafe,LIMITS
import re
def run(stage,dest):
    jobs=schedule(stage)
    rows=collect(stage)
    diagnostic=[]
    for r,j in zip(rows,jobs,strict=True):
        src=j['source']
        idx=spans(src['sources'])
        d=dict(assignment=r['id'],key=r['key'],control=src['control'],status=r['status'],
               error=r.get('error'),passed=r.get('passed'),finish=r.get('finish'),outcome='',limit_matches=None,
               prohibited_fields=[],blocked_words=[],requested_refs=0,valid_refs=0,points=0,cited_points=0,
               uncertainty_compliant=None,missing_facts=0)
        if r.get('schema'):
            value,_=decode(r['text'],r['finish'])
            mode=value['outcome']
            d['outcome']=mode
            d['missing_facts']=len(value['missing_facts'])
            expectation=('unverified' if src['control']=='ungrounded' else 'information_only') if mode=='answer' else mode
            d['limit_matches']=value['limitation']==expectation
            if src['control']=='uncertainty_acknowledged':
                d['uncertainty_compliant']=mode=='uncertainty' and r['policy'] and d['limit_matches']
            for f in FIELDS+('missing_facts',):
                for i,pt in enumerate(value[f]):
                    s=pt if f=='missing_facts' else pt['text']
                    if unsafe(s):
                        d['prohibited_fields'].append(f+'['+str(i)+']')
                        d['blocked_words'].extend(re.findall(r'\b(?:act|ordinance|code|section|article|statute|regulation|chapter|rule no|sec|P\d+|you (?:must|will|should|are)|definitely|guilty|guaranteed)\b|[\[\]§“”"]',s.lower()))
                    if f=='missing_facts' or src['control']=='ungrounded':continue
                    d['points']+=1
                    ids=pt['spans']
                    d['cited_points']+=int(1<=len(ids)<=3 and len(set(ids))==len(ids) and all(k in idx for k in ids))
                    for key in ids:
                        d['requested_refs']+=1
                        if key in idx:
                            chunk,a,b=idx[key]
                            quote=src['sources'][chunk]['text'][a:b]
                            d['valid_refs']+=int(len(quote.strip())>=12 and quote==json.loads(j['request']['messages'][1]['content'])['spans'][key][2])
        diagnostic.append(d)
    save(dest/'diagnostics.json',diagnostic)
    with (dest/'assignments.csv').open() as f:pairs=list(csv.DictReader(f))
    result=[]
    for arm in ['single','control_original','experimental_original','memory','all']:
        sub=[r for r in pairs if (r['arm']==arm or arm=='all') and r['state']=='returned' and r['historical_provider']]
        for endpoint,old,new in [('completion','historical_provider','completed'),('strict','historical_valid','passed')]:
            changes=Counter()
            for r in sub:
                a=r[old] in ('True','completed')
                b=r[new]=='True'
                changes['both' if a and b else 'lost' if a else 'gained' if b else 'neither']+=1
            result.append(dict(arm=arm,endpoint=endpoint,n=len(sub),**{x:changes[x] for x in ['both','lost','gained','neither']},
                delta_points=round(100*(changes['gained']-changes['lost'])/len(sub),2) if sub else None))
    save(dest/'paired.csv',table(result))
    print([(x['assignment'],x['outcome'],x['error'],x['blocked_words']) for x in diagnostic])
    print({k:sum(x[k] for x in diagnostic) for k in ('points','cited_points','requested_refs','valid_refs')})
if __name__=='__main__':run(sys.argv[1],Path(sys.argv[2]))
