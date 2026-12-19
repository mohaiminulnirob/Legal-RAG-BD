"""Offline report builder. Requires complete, checksummed paired results."""
import argparse
from collections import Counter, defaultdict
from itertools import combinations
import csv
import io
import json
from pathlib import Path
from statistics import mean,median
import sys

from run import BENCH, HERE, digest
sys.path.insert(0,str(HERE.parent/'phase17c'))
from alignment import Step, align

ARMS = ('control','experimental')
MODES = ('exact','compatible')


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def score(gold, ids, first=False):
    ranked = list(dict.fromkeys(ids))
    found = set(ranked[:5] if first else ranked)
    n = len(gold & found)
    return dict(recall=n/len(gold) if gold else 0, precision=n/(5 if first else len(found) or 1), hit=int(n>0))


def avg(rows, prefix):
    return {m:mean(r[prefix+m] for r in rows) for m in ('recall','precision','hit')}


def signature(steps):
    return [tuple(s[k] for k in ('issue_type','objective','retrieval_query','depends_on','required_evidence_types')) for s in steps]


def evaluate_case(item, run, mode):
    q = item['query_id']
    exp = item['expected_reasoning_steps']
    def project(seq):
        return [Step(s['step_id'],s['issue_type'],s['objective']) for s in seq]
    links = align(mode,item['query'],project(exp),project(run['steps']))
    by_id = {s['step_id']:s for s in run['steps']}
    calls = run['calls']
    first = {}
    for c,d in zip(calls,run['decisions'],strict=True):
        sid = c['step_id']
        check(sid==d['step_id'] and c['query']==by_id[sid]['retrieval_query'],q)
        first.setdefault(sid,c['chunk_ids'])
    final = {sid:[x['chunk_id'] for x in s['evidence']] for sid,s in by_id.items()}
    gold = set()
    steps = []
    for e in exp:
        key = e['step_id']
        sid,reason = links.get(key,('', 'unmatched'))
        g = {x['chunk_id'] for x in e['relevant_evidence']}
        check(g,(q,key))
        gold.update(g)
        s = dict(query_id=q,expected_id=key,expected_issue=e['issue_type'],objective=e['objective'],
                 system_id=sid,system_issue=by_id[sid]['issue_type'] if sid else '',
                 generated=by_id[sid]['objective'] if sid else '',basis=reason,
                 reached=sid in first,gold=sorted(g),own=sorted(g.intersection(final.get(sid,[]))))
        s.update({'initial_'+k:v for k,v in score(g,first.get(sid,[]),True).items()})
        s.update(score(g,final.get(sid,[])))
        steps.append(s)
    predicted = {'completed':'answer','no_reasoning_steps':'out_of_scope',
                 'uncertainty_acknowledged':'uncertainty','stopped':'stop',
                 'awaiting_clarification':'clarify'}[run['status']]
    if predicted=='answer' and any(a['action']=='clarify' for a in run['decisions']):
        predicted='clarify'
    raw = item['expected_outcome']
    target = 'uncertainty' if raw=='answer' and any(not s['hit'] for s in steps) else raw
    union = {x for seq in final.values() for x in seq}
    ids = [x for c in calls for x in c['chunk_ids']]
    unused = [k for k in by_id if k not in {v[0] for v in links.values()}]
    repeated = [(a,b) for a,b in combinations(by_id,2) if by_id[a]['issue_type']==by_id[b]['issue_type']]
    overlaps = [len(set(final[a]) & set(final[b])) / len(set(final[a]) | set(final[b]))
                for a,b in repeated if final[a] and final[b]]
    def duplicates(k):
        return len(by_id)-len({' '.join(s[k].casefold().split()) for s in by_id.values()})
    row = dict(query_id=q,expected=len(exp),planned=len(by_id),executed=len(first),aligned=len(links),
               unpaired=unused,extra=len(unused),duplicate_objectives=duplicates('objective'),
               duplicate_queries=duplicates('retrieval_query'),complete=bool(exp) and len(links)==len(exp),
               reached_all=bool(exp) and all(s['reached'] for s in steps),
               own_hits=sum(s['hit'] for s in steps),all_hit=bool(exp) and all(s['hit'] for s in steps),
               gold_count=len(gold),raw=raw,target=target,predicted=predicted,correct=int(predicted==target),
               raw_correct=int(predicted==raw),external=raw=='clarify' and item['fact_detection_status']=='requires_external_annotation',
               calls=len(calls),returned=len(ids),unique=len(set(ids)),candidates=sum(c['candidate_k'] for c in calls),
               same_type_pairs=len(repeated),executed_pairs=len(overlaps),
               max_evidence_jaccard=max(overlaps,default=None),
               identical_nonempty_sets=overlaps.count(1.0),
               seconds=run['seconds'],planning_ms=1000*run['planning_seconds'])
    row.update(score(gold,union))
    row.update({'initial_'+k:v for k,v in score(gold,calls[0]['chunk_ids'] if calls else [],True).items()})
    return row,steps


def summary(rows,steps):
    has = [r for r in rows if r['gold_count']]
    comp = [r for r in rows if not r['external']]
    counts = defaultdict(Counter)
    for r in rows:
        counts[r['target']][r['predicted']]+=1
    out = {k:sum(q[k] for q in rows) for k in
           'planned executed aligned extra duplicate_objectives duplicate_queries complete reached_all own_hits all_hit correct raw_correct calls returned unique candidates seconds planning_ms same_type_pairs executed_pairs identical_nonempty_sets'.split()}
    out.update(coverage=out['aligned']/len(steps), objective_completion=out['complete']/len(has),
               steps=avg(steps,''),initial_steps=avg(steps,'initial_'),
               queries=avg(has,''),initial_queries=avg(has,'initial_'),
               accuracy=out['correct']/len(rows), comparable_accuracy=mean(q['correct'] for q in comp),
               confusion=counts,median_seconds=median(q['seconds'] for q in rows),
               p95_seconds=sorted(q['seconds'] for q in rows)[-3])
    return out


def csv_text(rows):
    buf = io.StringIO(newline='')
    w = csv.DictWriter(buf,fieldnames=list(rows[0]),lineterminator='\n')
    w.writeheader()
    for row in rows:
        w.writerow({k:json.dumps(v) if isinstance(v,list) else v for k,v in row.items()})
    return buf.getvalue()


def compare(dest):
    manifest = json.loads((dest/'manifest.json').read_bytes())
    check(manifest['benchmark']==digest(BENCH),'benchmark changed')
    for name,h in manifest['files'].items():
        check(digest((dest if name=='pairs.jsonl' else HERE)/name)==h,name)
    pairs = list(map(json.loads,(dest/'pairs.jsonl').read_bytes().splitlines()))
    items = json.loads(BENCH.read_bytes())['items']
    frozen = json.loads((BENCH.parent/'reasoning/results/phase16_comparison_corrected.json').read_bytes())['per_query']
    diffs = defaultdict(list)
    changed = []
    for item,pair,old in zip(items,pairs,frozen,strict=True):
        q = pair['query_id']
        check(item['query_id']==q==old['query_id'] and pair['query']==item['query'],q)
        c,x = (pair[a] for a in ARMS)
        if signature(c['steps'])!=signature(x['steps']):
            changed.append(q)
        else:
            for k in ('steps','status','decisions','assessments'):
                if c[k]!=x[k]:
                    diffs['same_plan_'+k].append(q)
        old_calls = old['retrieval_cost']['phase14_adaptive']['calls']
        if [{k:v for k,v in call.items() if k!='seconds'} for call in c['calls']]!=old_calls:
            diffs['historical_calls'].append(q)
        for k,orig in [('decisions','action_decisions'),('status','reasoning_state')]:
            if c[k]!=old[orig]:
                diffs['historical_'+k].append(q)
        if [{k:s[k] for k in ('step_id','issue_type','required_evidence_types')} for s in c['steps']]!=old['planned_steps']:
            diffs['historical_plan'].append(q)
        if {x['chunk_id'] for s in c['steps'] for x in s['evidence']}!=set(old['adaptive_final_evidence_ids']):
            diffs['historical_union'].append(q)
    allq,alls = [],[]
    result = dict(changed=changed,drift=diffs)
    for mode in MODES:
        result[mode] = {}
        for arm in ARMS:
            rows,steps = [],[]
            for item,pair in zip(items,pairs,strict=True):
                r,ss = evaluate_case(item,pair[arm],mode)
                rows.append(dict(mode=mode,arm=arm,changed=r['query_id'] in changed,**r))
                steps.extend(dict(mode=mode,arm=arm,**s) for s in ss)
            check((len(rows),len(steps))==(55,62),'size')
            result[mode][arm] = summary(rows,steps)
            allq.extend(rows)
            alls.extend(steps)
    delta = []
    for mode in MODES:
        groups = [[r for r in allq if r['mode']==mode and r['arm']==arm] for arm in ARMS]
        for a,b in zip(*groups,strict=True):
            check(a['query_id']==b['query_id'],'unpaired rows')
            d = dict(query_id=a['query_id'],mode=mode,changed=a['changed'],
                     control_decision=a['predicted'],experimental_decision=b['predicted'],
                     control_target=a['target'],experimental_target=b['target'])
            for k in ('planned executed aligned extra complete reached_all own_hits all_hit raw_correct '
                      'correct initial_recall recall precision hit calls candidates returned unique seconds').split():
                d['delta_'+k]=b[k]-a[k]
            delta.append(d)
    return {'summary.json':json.dumps(result,indent=2)+'\n','queries.csv':csv_text(allq),
            'steps.csv':csv_text(alls),'deltas.csv':csv_text(delta)}


if __name__=='__main__':
    p = argparse.ArgumentParser()
    p.add_argument('run',type=Path)
    p.add_argument('--verify',action='store_true')
    args = p.parse_args()
    for name,body in compare(args.run).items():
        path=args.run/name
        if args.verify:
            check(path.read_bytes()==body.encode(),name)
        else:
            with path.open('xb') as f:
                f.write(body.encode())
        print(name)
