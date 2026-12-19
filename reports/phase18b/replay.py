"""Phase 18B. Frozen retrieval replay, no new retrieval or decision inference."""
import argparse
from collections import Counter
import csv
from dataclasses import asdict
import json
from pathlib import Path
from statistics import median,mean
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FRESH = HERE.parent/'phase18a/fresh'
sys.path[:0] = [str(ROOT)] + [str(HERE.parent/x) for x in ('phase18a','phase17c','phase17d')]
from attribute import Store
from src.reasoning.schemas import IssueType, ReasoningStep
from compare import (ARMS, MODES, BENCH, check, csv_text, evaluate_case, score, summary)
from package import corpus
from review import verify_manifest


def project(step):
    return ReasoningStep(step['step_id'],IssueType(step['issue_type']),step['objective'],
                         step['retrieval_query'],tuple(step['required_evidence_types']),tuple(step['depends_on']))


def replay(steps,calls,docs,enabled):
    """Only the current batch is passed to Store. Never expose post-run judgments."""
    targets = {s.step_id:s for s in steps}
    store,events = Store(),[]
    for c in calls:
        step = targets[c['step_id']]
        check(step.retrieval_query==c['query'],'query mismatch')
        events.append(store.observe(step,[docs[x] for x in c['chunk_ids']],enabled))
    return store,events


def apply(run,events):
    last = {e['target']:e for e in events}
    output = []
    for s in run['steps']:
        e = last.get(s['step_id'],dict(native=[],allocated=[]))
        check(e['native']==[x['chunk_id'] for x in s['evidence']],s['step_id'])
        ids = e['allocated']
        check(len(ids)==len(set(ids))==len(e['native']),'budget or duplicate')
        # This is a scoring projection only. Original provenance lives in pairs.jsonl and ledger.
        output.append(dict(s,evidence=[dict(chunk_id=x) for x in ids]))
    return dict(run,steps=output)


def allocation_inputs():
    verify_manifest(HERE/'prior.sha256')
    verify_manifest(HERE.parent/'phase17a/baseline.sha256')
    pairs = list(map(json.loads,(FRESH/'pairs.jsonl').read_bytes().splitlines()))
    keys = {k for p in pairs for arm in ARMS for c in p[arm]['calls'] for k in c['chunk_ids']}
    raw = corpus('legal_sections.json',keys)
    docs = {k:dict(chunk_id=k,section_content=v['section_content'],section_id=v['section_id'],
                   section_title=v['section_title']) for k,v in raw.items()}
    return pairs,docs


def allocate(pairs,docs):
    runs,ledgers = {},[]
    for arm in ARMS:
        for p in pairs:
            r,q = p[arm],p['query_id']
            for strategy in ('native','reuse'):
                store,events = replay(list(map(project,r['steps'])),r['calls'],docs,strategy=='reuse')
                scored = apply(r,events)
                runs[arm,q,strategy] = (scored,events)
                if strategy=='reuse':
                    ledgers.append(dict(planner=arm,query_id=q,events=events,
                        provenance={k:[asdict(s) for s in sources] for k,sources in store.sources.items()},
                        final_native=[dict(step_id=s['step_id'],evidence=s['evidence']) for s in r['steps']]))
    return runs,ledgers


def diagnostics(row,steps,run,events):
    flat = [e['chunk_id'] for s in run['steps'] for e in s['evidence']]
    latest = {e['target']:e for e in events}
    pool = {k for c in run['calls'] for k in c['chunk_ids']}
    row.update(slots=len(flat),duplicate_excess=len(flat)-len(set(flat)),
               reused=sum(e['incoming'] is not None for e in latest.values()),
               executed_multi=len(latest)>1,attached_unique=len(set(flat)))
    for s in steps:
        event = latest.get(s['system_id'])
        cutoff = event['call'] if event else 0
        prefix = {k for c in run['calls'][:cutoff] for k in c['chunk_ids']}
        gold = set(s['gold'])
        ids = event['allocated'] if event else []
        check(set(ids)<=prefix,'future leakage')
        s.update(slots=len(ids),ids=ids,all_ids=gold<=set(ids),cutoff=cutoff,
                 incoming=event['incoming'] if event else '',displaced=event['displaced'] if event else '')
        # Evaluation only. The assignment-free ceiling may even credit missing objectives.
        for label,available in [('prefix',prefix),('retrospective',pool if event else set()),('free_pool',pool)]:
            s.update({label+'_'+k:v for k,v in score(gold,available).items()})
    row['all_ids']=bool(steps) and all(s['all_ids'] for s in steps)


def counts(rows,steps):
    d = summary(rows,steps)
    # Historical retrieval timing belongs to Phase 18A only.
    for k in ['seconds','planning_ms','p95_seconds','median_seconds']:
        del d[k]
    d.update({k:sum(r[k] for r in rows) for k in ['slots','duplicate_excess','reused','all_ids','executed_multi','attached_unique']})
    d['step_all_ids'] = sum(s['all_ids'] for s in steps)
    d['matched_slots'] = sum(s['slots'] for s in steps)
    d['matched_gold_slots'] = sum(len(s['own']) for s in steps)
    d['slot_precision'] = d['matched_gold_slots']/d['matched_slots']
    d['eligible_queries_with_reuse'] = sum(r['reused']>0 for r in rows)
    d['diagnostics'] = {name:dict(hits=sum(s[name+'_hit'] for s in steps),
                            recall=mean(s[name+'_recall'] for s in steps))
                        for name in ('prefix','retrospective','free_pool')}
    return d


def transfer_rows(arm,q,mode,events,steps):
    by_sid = {s['system_id']:s for s in steps if s['system_id']}
    for e in events:
        if not e['incoming']:
            continue
        s = by_sid.get(e['target'])
        g = set(s['gold']) if s else set()
        c = next(c for c in e['candidates'] if c['chunk_id']==e['incoming'])
        yield dict(planner=arm,mode=mode,query_id=q,target=e['target'],call=e['call'],
                   final=not any(later['target']==e['target'] for later in events[e['call']:]),
                   expected=s['expected_id'] if s else '',incoming=e['incoming'],displaced=e['displaced'],
                   incoming_gold=e['incoming'] in g if s else None,displaced_gold=e['displaced'] in g if s else None,
                   score=c['score'],weak_score=e['weak_score'],matches=c['matches'],focus=c['focus'],context=c['context'],
                   source_step=c['source']['step'],source_call=c['source']['call'],source_rank=c['source']['rank'])


def results(pairs,docs):
    runs,ledgers = allocate(pairs,docs)
    items = json.loads(BENCH.read_bytes())['items']
    prior = json.loads((FRESH/'summary.json').read_bytes())
    allq,alls,moves = [],[],[]
    metrics = {}
    for arm in ARMS:
        metrics[arm]={}
        for mode in MODES:
            config = metrics[arm][mode] = {}
            for strategy in ('native','reuse'):
                rows,steps=[],[]
                for b,p in zip(items,pairs,strict=True):
                    q = b['query_id']
                    check(q==p['query_id'] and b['query']==p['query'],q)
                    run,events = runs[arm,q,strategy]
                    row,ss = evaluate_case(b,run,mode)
                    diagnostics(row,ss,run,events)
                    row['seconds']=row['planning_ms']=0  # common Phase 18A aggregator expects timing keys
                    meta = dict(planner=arm,mode=mode,strategy=strategy)
                    rows.append(dict(**meta,**row))
                    steps.extend(dict(**meta,**s) for s in ss)
                    if strategy=='reuse':
                        moves.extend(transfer_rows(arm,q,mode,events,ss))
                check((len(rows),len(steps))==(55,62),'coverage')
                m = config[strategy] = counts(rows,steps)
                for key in ('calls','returned','candidates','unique','raw_correct','planned','executed','aligned'):
                    check(m[key]==prior[mode][arm][key],key)
                if strategy=='native':
                    for key in ('initial_steps','steps','queries','correct','confusion','accuracy','all_hit'):
                        check(m[key]==prior[mode][arm][key],(arm,mode,key))
                    base_rows,base_steps=rows,steps
                else:
                    for x,y in zip(base_rows,rows,strict=True):
                        check(all(x[k]==y[k] for k in ('slots','predicted','calls','returned','candidates','unique')),x['query_id'])
                    for s,t in zip(base_steps,steps,strict=True):
                        check(s['slots']==t['slots'] and s['system_id']==t['system_id'],'allocation drift')
                    final = [r for r in moves if r['planner']==arm and r['mode']==mode and r['final']]
                    matched = [r for r in final if r['expected']]
                    config['changes']=dict(
                        additional_hits=sum(t['hit']>s['hit'] for s,t in zip(base_steps,steps)),
                        lost_hits=sum(t['hit']<s['hit'] for s,t in zip(base_steps,steps)),
                        final_transfers=len(final),assessable=len(matched),
                        incoming_matches=sum(x['incoming_gold'] for x in matched),
                        displaced_matches=sum(x['displaced_gold'] for x in matched),
                        possible_incorrect=sum(not x['incoming_gold'] for x in matched),
                        changed_targets=sum(x['target']!=y['target'] for x,y in zip(base_rows,rows)))
                allq.extend({k:v for k,v in r.items() if k not in ('seconds','planning_ms')} for r in rows)
                alls.extend(steps)
    lookup = {(s['planner'],s['strategy'],s['query_id'],s['expected_id']):s for s in alls if s['mode']=='exact'}
    investigation=[]
    with (HERE.parent/'phase17b/export/steps.csv').open(encoding='utf8') as f:
        for old in csv.DictReader(f):
            if old['location']!='other_call':
                continue
            q,k = old['query_id'],old['expected_id']
            row = dict(query_id=q,expected_id=k,issue=old['issue'],original_alignment=old['alignment'],original_ranks=old['ranks'])
            for arm in ARMS:
                s=lookup[arm,'native',q,k]
                t=lookup[arm,'reuse',q,k]
                row.update({arm+'_'+field:s[field] for field in ('system_id','reached','prefix_hit','retrospective_hit','free_pool_hit','hit')})
                row[arm+'_reuse_hit']=t['hit']
                row[arm+'_reason']=('no matched target' if not s['system_id'] else 'not executed' if not s['reached']
                    else 'native hit' if s['hit'] else 'recovered' if t['hit'] else 'available but not credited'
                    if s['prefix_hit'] else 'future only' if s['retrospective_hit'] else 'absent')
            investigation.append(row)
    check(len(investigation)==20,'prior cases')
    return {'summary.json':json.dumps(metrics,indent=2,sort_keys=True)+'\n',
            'ledger.jsonl':''.join(json.dumps(x,sort_keys=True)+'\n' for x in ledgers),
            'queries.csv':csv_text(allq),'steps.csv':csv_text(alls),'prior20.csv':csv_text(investigation),
            'transfers.csv':csv_text(moves) if moves else 'planner,mode,query_id,target,call,final,incoming,displaced\n'}


def timing(pairs,docs,n=31):
    times = {}
    for arm in ARMS:
        inputs = [(list(map(project,p[arm]['steps'])),p[arm]['calls']) for p in pairs]
        samples = {'native':[],'reuse':[]}
        for i in range(n+1):
            for variant in list(samples)[::1 if i%2==0 else -1]:
                start=time.perf_counter_ns()
                for steps,calls in inputs:
                    replay(steps,calls,docs,variant=='reuse')
                if i:
                    samples[variant].append((time.perf_counter_ns()-start)/1e6)
        times[arm]={k:dict(batch_ms=v,median_batch_ms=median(v),median_batch_us_per_query=median(v)*1000/len(inputs),
                           p95_batch_ms=sorted(v)[-2]) for k,v in samples.items()}
    return json.dumps(times,indent=2)+'\n'


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--create',type=Path,help='New output directory. Default checks existing deterministic exports.')
    args=p.parse_args()
    dest=args.create or HERE/'results'
    pairs,docs=allocation_inputs()
    files=results(pairs,docs)
    if args.create:
        dest.mkdir()
        files['timing.json']=timing(pairs,docs)
    for name,value in files.items():
        path=dest/name
        if args.create:
            with path.open('xb') as f:
                f.write(value.encode())
        else:
            check(path.read_bytes()==value.encode(),name)
        print(name)
