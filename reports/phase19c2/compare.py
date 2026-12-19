"""Offline only. Distinct means distinct network payloads within each version."""
import csv,io,statistics
from study import *
from audit import diagnose
from answers import blind

def table(rows):
    f=io.StringIO()
    w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    return f.getvalue()

def old(j,h):
    x=json.loads((B/'live'/(h['hash']+'.json')).read_bytes())
    a=diagnose(x,j['src'])
    flags=set(a['flags'])
    ok=a['original']=='pass'
    require(ok==(h['valid']=='True'),'historical verdict')
    obj=h['json_object']=='True'
    terminal=j['src']['control'] in FIXED
    return dict(key=h['hash'],local=False,completed=h['provider']=='completed',parsed=obj,
      schema=obj and not flags.intersection({'missing_keys','extra_keys','field_type','citation_type'}),
      consistent=('terminal_nonempty' not in flags) if terminal and obj and 'field_type' not in flags else None,
      traceable=not flags.intersection({'citation_keys','citation_defect','missing_citations','citation_type'}) if obj and (a.get('citation_count') or 'missing_citations' in flags) else None,
      passed=ok,error=None if ok else h['reason'],seconds=x['seconds'],usage=x['raw']['usage'])

def prior(j,x):
    return dict(x,local=False,consistent=x['policy'],traceable=x['citations'] if j['src']['sources'] else None)

def flat(v,j,r):
    u=r.get('usage') or {}
    d=u.get('completion_tokens_details') or u.get('output_tokens_details') or {}
    return dict(version=v,id=j['id'],arm=j['arm'],query=j['query'],key=r['key'],
       **{k:r.get(k) for k in ('local','completed','parsed','schema','assembled','traceable','consistent','original_guard','passed','error','action','points','links','valid_links','weak_overlap','seconds')},
       prompt=u.get('prompt_tokens',u.get('input_tokens')),output=u.get('completion_tokens',u.get('output_tokens')),
       reasoning=d.get('reasoning_tokens'))

def metric(rows,version,group,unit):
    def rate(k):
        if k=='completed':
            values=[bool(r[k]) for r in rows if not r['local']]
            return f'{sum(values)}/{len(values)}' if values else '-'
        values=[r[k] for r in rows if r[k]!=None]
        return f'{sum(values)}/{len(values)}' if values else '-'
    return dict(version=version,group=group,unit=unit,n=len(rows),local=sum(r['local'] for r in rows),
      **{k:rate(k) for k in ('completed','parsed','schema','assembled','traceable','consistent','original_guard','passed')},
      failures=json.dumps(Counter(r['error'] for r in rows if r['error'])))

def aggregate(data):
    metrics=[]
    cost=[]
    for group,qs in [('repeat',REPEAT),('extra',EXTRA),('all',PILOT)]:
        for v in ('19B','19C.1','19C.2'):
            sub=[x for x in data if x['version']==v and x['query'] in qs]
            if len(sub)!=4*len(qs):continue
            hosted=[x for x in sub if not x['local']]
            uniq=list({x['key']:x for x in hosted}.values())
            for label,rows in [('assigned',sub),('hosted_assigned',hosted),('requests',uniq)]+[(a,[r for r in sub if r['arm']==a]) for a in sorted(set(r['arm'] for r in sub))]:
                metrics.append(metric(rows,v,group,label))
            timed=[x['seconds'] for x in uniq if x['seconds']!=None]
            cost.append(dict(version=v,group=group,required=len(uniq),attempts=len(timed),metered=sum(x['prompt']!=None for x in uniq),
                   **{k:sum(x[k] or 0 for x in uniq) for k in ('prompt','output','reasoning')},
                   seconds=round(sum(timed),3),median=round(statistics.median(timed),3) if timed else None,usd=0))
    return metrics,cost

def compile_results():
    locked()
    jobs=plan('pilot')
    current=list(results('pilot'))
    with (B/'snapshot/ledger.csv').open() as f:
        oldrows={x['query']+'_'+x['arm']:x for x in csv.DictReader(f)}
    priorrows={x['id']:x for x in json.loads((R/'hosted19c/pilot_snapshot/ledger.json').read_bytes())}
    data=[]
    diagnostics=[]
    packets=[]
    for j,r in zip(jobs,current,strict=True):
        i=j['id']
        data.append(flat('19B',j,old(j,oldrows[i])))
        if i in priorrows:data.append(flat('19C.1',j,prior(j,priorrows[i])))
        data.append(flat('19C.2',j,r))
        rec=receipt(j) or {}
        details=rec.get('details') or {}
        failed=details.get('failed_generation')
        if rec.get('error'):
            valid=None
            if failed:
                try:valid=Draft202012Validator(definition(j['task'])).is_valid(parse(failed))
                except (ValueError,TypeError):valid=False
            check={}
            if failed and valid is False:
                try:
                    errors=Draft202012Validator(definition(j['task'])).iter_errors(parse(failed))
                    check['violations']=[e.message for err in errors for e in (err.context or [err])]
                except (ValueError,TypeError):check['violations']=['invalid JSON']
            if valid:
                canonical,notes=normalize(j['src'],parse(failed))
                check['draft_action']=canonical['outcome']
                try:
                    visible=render(j['src'],canonical,notes)
                    check['draft_guard']=True
                    check['distinct_span_refs']=len(visible.get('references',{}))
                except Invalid as e:
                    check.update(draft_guard=False,reason=str(e))
            diagnostics.append(dict(id=i,key=j['key'],status=rec.get('status'),code=details.get('code'),message=details.get('message'),artifact=bool(failed),local_schema=valid,**check))
        answer=r.get('rendered') or r.get('text') or failed
        if answer:
            packets.append(dict(id=i,question=j['src']['question'],sources=j['src']['sources'],answer=answer))
    return current,data,diagnostics,packets

def closed(rows):
    # Report a quota-blocked schedule separately from already violated necessary conditions.
    return decision(rows)=='blocked' and [r['id'] for r in rows if r['error']=='unattempted']==['q050_single'] and any(r['error']=='BadRequestError' for r in rows)

if __name__=='__main__':
    rows,data,diag,packets=compile_results()
    metrics,cost=aggregate(data)
    print(decision(rows),len(packets),Counter(x['error'] for x in rows))
    print([(x['id'],x['code'],x['local_schema']) for x in diag])
    if sys.argv[1:]==['snapshot']:
        require(closed(rows),'only snapshot the quota-stopped schedule')
        dest=HERE/'pilot_snapshot'
        dest.mkdir(exist_ok=True)
        save(dest/'ledger.json',rows)
        save(HERE/'provider_errors.json',diag)
        save(HERE/'assignments.csv',table(data))
        save(HERE/'comparison.csv',table(metrics))
        save(HERE/'cost.csv',table(cost))
        save(HERE/'full_schedule.csv',table([dict(id=j['id'],key=j['key'],local=j['local'],status='unattempted',reason='pilot_failed') for j in plan('full')]))
        if not (dest/'private').exists():blind(packets,dest/'private')
