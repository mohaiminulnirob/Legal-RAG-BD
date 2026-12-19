"""Score assessments and fresh paths after inference. No gold inputs to the checker."""
from collections import Counter
import argparse
from fixed import HERE, PLANS, FROZEN, BENCH, digest, json, check, Path
from compare import evaluate_case, summary, csv_text, signature, MODES
from crosscheck import adapter
from src.evaluation.reasoning_comparison import score_comparison


def proxy(rows):
    evaluable=[r for r in rows if r['matched']]
    hits=[r for r in evaluable if r['hit']]
    misses=[r for r in evaluable if not r['hit']]
    return dict(n=len(rows),status=Counter(r['status'] for r in rows),matched=len(evaluable),
                hits=len(hits),misses=len(misses),
                supported_miss=sum(x['status']=='supported' for x in misses),
                supported_hit=sum(x['status']=='supported' for x in hits),
                withheld_hit=sum(x['status']!='supported' for x in hits),
                credited_hit=sum(x['status']=='supported' and x['accepted_overlap'] for x in hits),
                by_requirement=Counter('+'.join(r['requirements'])+'/'+r['status'] for r in rows))


def rating(assessment,attached,match):
    ids=set(assessment['relevant_evidence_ids'])
    check(ids<=set(attached),'provenance mismatch')
    gold=set(match['gold']) if match else set()
    return dict(status=assessment['status'],matched=bool(match),hit=bool(gold.intersection(attached)),
                accepted_overlap=bool(ids & gold),target_ids=sorted(gold),accepted=sorted(ids),
                missing=assessment['missing_requirements'],reasons=assessment['reason_codes'])


def stage_a(items,pairs,fixed):
    results,rows={},[]
    for p in PLANS:
        results[p]={}
        for mode in MODES:
            lookup={}
            for b,r in zip(items,pairs,strict=True):
                _,steps=evaluate_case(b,r[p],mode)
                for s in steps:
                    if s['system_id']:
                        lookup[b['query_id'],s['system_id']]=s
            records=[]
            for r in fixed:
                if r['planner']!=p:
                    continue
                check(r['recorded']==r['reconstructed'],'reconstruction drift')
                target=lookup.get((r['query_id'],r['step_id']))
                for checker,key in [('original','recorded'),('specific','alternative')]:
                    records.append(dict(mode=mode,planner=p,checker=checker,query_id=r['query_id'],
                        step_id=r['step_id'],attempt_call=r['call'],final=r['final'],objective=r['objective'],
                        requirements=r['requirements'],attached=r['attached'],action_held=r['frozen_action'],
                        **rating(r[key],r['attached'],target)))
            rows.extend(records)
            final=[r for r in records if r['final']]
            results[p][mode]={}
            for scope,sample in [('attempts',records),('final',final)]:
                left,right=sample[::2],sample[1::2]
                results[p][mode][scope]=dict(original=proxy(left),specific=proxy(right),
                    transitions=Counter(x['status']+' -> '+y['status'] for x,y in zip(left,right,strict=True)))
    return results,rows


def stable(run):
    return dict(plan=signature(run['steps']),calls=[{k:v for k,v in c.items() if k!='seconds'} for c in run['calls']],
                steps=run['steps'],status=run['status'],assessments=run['assessments'],decisions=run['decisions'])


def stage_b(items,pairs,fresh):
    totals,queries,steps,ratings,changes={},{},[],[],[]
    for b,f,r in zip(items,pairs,fresh,strict=True):
        check(b['query_id']==f['query_id']==r['query_id'] and b['query']==f['query']==r['query'],'key drift')
        for p in PLANS:
            c,x=[r['arms'][p+'_'+s] for s in ('original','specific')]
            check(signature(c['steps'])==signature(x['steps'])==signature(f[p]['steps']),b['query_id'])
            check(c['kind']==x['kind']==f[p]['kind'],'analysis drift')
            for a,d in zip(c['calls'],x['calls']):
                if (a['step_id'],a['top_k'])!=(d['step_id'],d['top_k']):
                    break
                check(a['chunk_ids']==d['chunk_ids'],'shared prefix drift')
    for mode in MODES:
        totals[mode]={}
        for p in PLANS:
            for checker in ('original','specific'):
                name=p+'_'+checker
                data,ss,assessments=[],[],[]
                drift=[]
                for b,f,r in zip(items,pairs,fresh,strict=True):
                    run=r['arms'][name]
                    if checker=='original' and stable(f[p])!=stable(run):
                        drift.append(r['query_id'])
                    meta=dict(mode=mode,planner=p,checker=checker)
                    row,expected=evaluate_case(b,run,mode)
                    mapping={s['system_id']:s for s in expected if s['system_id']}
                    last={a['step_id']:a for a in run['assessments']}
                    done={d['step_id'] for d in run['decisions'] if d['action']=='continue'}
                    check(len(run['calls'])==len(run['provenance'])==len(run['assessments']),'attempt drift')
                    for a,z,c in zip(run['assessments'],run['provenance'],run['calls'],strict=True):
                        check(a['step_id']==z['step_id']==c['step_id'],'attribution drift')
                        check(len(z['records'])==a['evidence_count'],'count drift')
                    for step in run['steps']:
                        sid=step['step_id']
                        if sid in last:
                            attached=[v['chunk_id'] for v in step['evidence']]
                            assessments.append(dict(**meta,query_id=r['query_id'],step_id=sid,objective=step['objective'],
                                requirements=step['required_evidence_types'],attached=attached,completed=sid in done,
                                **rating(last[sid],attached,mapping.get(sid))))
                    for s in expected:
                        sid=s['system_id']
                        ss.append(dict(**meta,**s,assessment=last.get(sid,{}).get('status','unreached' if sid else 'unaligned'),
                                       continued=sid in done))
                    actions=[d['step_id']+' '+d['action'] for d in run['decisions']]
                    data.append(dict(**meta,**row,status=run['status'],completed=len(done),actions=actions,
                        retries=row['calls']-row['executed'],assessment_ms=1000*sum(a['seconds'] for a in run['provenance'])))
                queries[mode,name]=data
                steps.extend(ss)
                ratings.extend(assessments)
                stats=summary(data,ss)
                stats.update(control_drift=drift,ratings=proxy(assessments),
                             terminal=Counter(x['status'] for x in data),
                             **{k:sum(x[k] for x in data) for k in ['completed','retries','assessment_ms']})
                totals[mode][name]=stats
                if mode=='exact':
                    runs={x['query_id']:x['arms'][name] for x in fresh}
                    orig=score_comparison(items,{}, {q:adapter(x) for q,x in runs.items()},
                                   adaptive_calls={q:x['calls'] for q,x in runs.items()})['metrics']
                    check(orig['adaptive_outcome_confusion']==stats['confusion'] and
                          orig['adaptive_outcome_accuracy']==stats['accuracy'],'original scorer decision drift')
                    for label,group in [('steps','per_step_final_coverage'),('queries','final_evidence_coverage')]:
                        for key,src in [('hit','hit_rate'),('recall','mean_recall'),('precision','mean_precision')]:
                            check(abs(stats[label][key]-orig[group][src])<1e-12,'original scorer evidence drift')
            for c,x in zip(queries[mode,p+'_original'],queries[mode,p+'_specific'],strict=True):
                changes.append(dict(mode=mode,planner=p,query_id=c['query_id'],path_changed=c['actions']!=x['actions'],
                    before=c['predicted'],after=x['predicted'],raw=c['raw'],original_target=c['target'],
                    specific_target=x['target'],before_path=c['actions'],after_path=x['actions'],
                    **{'delta_'+k:x[k]-c[k] for k in ['completed','executed','calls','retries','returned','own_hits',
                                                         'raw_correct','correct','recall','precision','seconds']}))
    return totals,[q for rows in queries.values() for q in rows],steps,ratings,changes


def analyze(dest):
    manifest=json.loads((dest/'manifest.json').read_bytes())
    check(digest(BENCH)==manifest['benchmark'],'benchmark')
    for name,h in manifest['files'].items():
        check(digest((dest if name=='runs.jsonl' else HERE)/name)==h,name)
    items=json.loads(BENCH.read_bytes())['items']
    pairs=list(map(json.loads,FROZEN.read_bytes().splitlines()))
    fresh=list(map(json.loads,(dest/'runs.jsonl').read_bytes().splitlines()))
    fixed=list(map(json.loads,(HERE/'stage_a.jsonl').read_bytes().splitlines()))
    check(len(fixed)==152 and len(fresh)==55,'incomplete')
    a,attempts=stage_a(items,pairs,fixed)
    b,queries,steps,ratings,changes=stage_b(items,pairs,fresh)
    return {'summary.json':json.dumps(dict(fixed=a,fresh=b),sort_keys=True,indent=2)+'\n',
            'fixed.csv':csv_text(attempts),'queries.csv':csv_text(queries),'steps.csv':csv_text(steps),
            'ratings.csv':csv_text(ratings),'changes.csv':csv_text(changes)}


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('fresh',type=Path)
    parser.add_argument('--create',action='store_true')
    args=parser.parse_args()
    for name,content in analyze(args.fresh).items():
        path=args.fresh/name
        if args.create:
            with path.open('xb') as f:
                f.write(content.encode())
        else:
            check(path.read_bytes()==content.encode(),name)
        print(name)
