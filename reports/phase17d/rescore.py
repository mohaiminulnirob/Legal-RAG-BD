"""Rescore fixed Phase 16 outcomes only after validating a pinned A release."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
from statistics import mean
import subprocess
import sys

from review import HERE, TRACE, check, inputs, key
from workflow import pinned, write


def evaluate(rows, mapping):
    links = {key(m):m['system_id'] for m in mapping}
    check(len(links)==len(mapping),'duplicate adjudicated key')
    steps,queries = [],[]
    expected = set()
    for r in rows:
        q = r['query_id']
        batches = r['retrieval_cost']['phase14_adaptive']['calls']
        pools = {c['step_id']:set(c['chunk_ids']) for c in batches}
        check(all(set(c['chunk_ids'])<=pools[c['step_id']] for c in batches),q)
        check(set().union(*pools.values())==set(r['adaptive_final_evidence_ids']),q)
        check(all(len(pools[a['step_id']])==a['evidence_count'] for a in r['assessments']),q)
        used, hits = set(),[]
        if not r['per_step_evidence']:
            expected.add((q,'scope'))
        for s in r['per_step_evidence']:
            k = (q,s['benchmark_step_id'])
            expected.add(k)
            sid = links[k]
            if sid:
                check(sid in pools and sid not in used,k)
                used.add(sid)
            original = s['system_step_id']
            check(pools.get(original,set())==set(s['final_retrieved_ids']),k)
            ids = pools.get(sid,set())
            gold = set(s['gold_evidence_ids'])
            check(gold,k)
            n = len(gold & ids)
            hits.append(bool(n))
            steps.append(dict(query_id=q,expected_id=k[1],original_id=original,system_id=sid,
                              recall=n/len(gold),precision=n/len(ids) if ids else 0,hit=int(bool(n)),
                              original_hit=s['gold_hit_final'],original_recall=s['final_coverage']['recall'],
                              original_precision=s['final_coverage']['precision']))
        raw,pred = r['expected_outcome'],r['adaptive_outcome']
        target = 'uncertainty' if raw=='answer' and not all(hits) else raw
        queries.append(dict(query_id=q,predicted=pred,target=target,raw=raw,
                            original_target=r['expected_outcome_given_retrieved_evidence'],
                            correct=target==pred,original_correct=r['adaptive_outcome_correct'],
                            external=r['clarification_expected_but_unobservable']))
    check(expected==set(links),'mapping coverage')
    comp = [q for q in queries if not q['external']]
    confusion = defaultdict(Counter)
    for q in queries:
        confusion[q['target']][q['predicted']]+=1
    return dict(steps=steps,queries=queries,aligned=sum(bool(s['system_id']) for s in steps),
                coverage=mean(bool(s['system_id']) for s in steps),
                evidence={k:mean(s[k] for s in steps) for k in
                          ['recall','precision','hit','original_recall','original_precision','original_hit']},
                accuracy=mean(q['correct'] for q in queries),
                comparable_accuracy=mean(q['correct'] for q in comp) if comp else None,
                original_accuracy=mean(q['original_correct'] for q in queries),
                gains=sum(q['correct']>q['original_correct'] for q in queries),
                losses=sum(q['correct']<q['original_correct'] for q in queries),
                confusion=confusion)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('release',type=Path)
    p.add_argument('--pin',required=True)
    p.add_argument('--out',type=Path,required=True)
    a = p.parse_args()
    release = pinned(a.release,a.pin,inputs())
    subprocess.run([sys.executable,'-B',str(HERE.parent/'phase17c/evaluate.py')],check=True)
    results = evaluate(json.loads(TRACE.read_bytes())['per_query'],release['mapping'])
    write(a.out,dict(mapping_sha256=a.pin,version=release['version'],trace=release['source'],
                     benchmark=release['benchmark'],relations=Counter(x['relation'] for x in release['mapping']),
                     scope='Alignment sensitivity only. Original evidence and target annotations retained.',
                     **results))


if __name__=='__main__':
    main()
