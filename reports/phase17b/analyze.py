"""Offline Phase 17B audit. Only writes below this directory."""
import argparse
import csv
import io
import json
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
DATA = HERE.parents[1] / 'data/benchmark'
TRACE = DATA / 'reasoning/results/phase16_comparison_corrected.json'


def check(ok, context):
    if not ok:
        raise ValueError(context)


def location(sid, gold, final, calls):
    """Use distinct IDs, retaining every occurrence and one-based rank."""
    ranks = [(i, c['step_id'], j, x) for i, c in enumerate(calls, 1)
             for j, x in enumerate(c['chunk_ids'], 1) if x in gold]
    if not gold:
        return 'no_gold', ranks
    if gold.intersection(final):
        return 'own_final', ranks
    if sid and not any(c['step_id'] == sid for c in calls):
        return 'no_call', ranks
    if any(step == sid for _, step, _, _ in ranks):
        return 'own_earlier_only', ranks
    return ('other_call' if ranks else 'absent'), ranks


def outcome(raw, target, pred, external):
    if external:
        return 'external_facts'
    if pred == target:
        return 'both_correct' if pred == raw else 'conditioned_only'
    if pred == raw:
        return 'raw_only'
    return 'neither'


def matrix(pairs):
    result = defaultdict(Counter)
    for expected, predicted in pairs:
        result[expected][predicted] += 1
    return dict(result)


def analyze(items, rows):
    queries, steps, calls, plans = [], [], [], []
    for b, r in zip(items, rows, strict=True):
        q = b['query_id']
        check(q == r['query_id'], q)
        batches = r['retrieval_cost']['phase14_adaptive']['calls']
        gold = set(r['gold_evidence_ids'])
        expected = {e['step_id']: e for e in b['expected_reasoning_steps']}
        actual = {p['step_id']: p for p in r['planned_steps']}
        assessments = {a['step_id']: a for a in r['assessments']}
        aligned = {s['system_step_id']: s['benchmark_step_id']
                   for s in r['per_step_evidence'] if s['system_step_id']}
        check(len(actual) == len(r['planned_steps']) == len(assessments)
              and actual.keys() == assessments.keys(), q)
        by_step = defaultdict(list)
        for i, (c, d) in enumerate(zip(batches, r['action_decisions'], strict=True), 1):
            sid = c['step_id']
            check(sid in actual and sid == d['step_id'], (q, i))
            by_step[sid].append(c)
            calls.append(dict(query_id=q, call=i, attempt=len(by_step[sid]),
                              issue=actual[sid]['issue_type'], **c, decision=d,
                              query_gold_ranks=[j for j,x in enumerate(c['chunk_ids'],1) if x in gold]))
        check(set(by_step) == set(actual), q)
        union = set(r['adaptive_final_evidence_ids'])
        check(union == {x for group in by_step.values() for x in group[-1]['chunk_ids']}, q)
        for sid, p in actual.items():
            a = assessments[sid]
            history = [d for d in r['action_decisions'] if d['step_id'] == sid]
            check(history[-1]['sufficiency'] == a['status'], (q, sid))
            plans.append(dict(query_id=q, **p, expected_id=aligned.get(sid), assessment=a,
                              decisions=history, last_call_ids=by_step[sid][-1]['chunk_ids'],
                              relevant_query_gold=sorted(gold.intersection(a['relevant_evidence_ids']))))
        qs = []
        for s in r['per_step_evidence']:
            sid = s['system_step_id']
            e = expected[s['benchmark_step_id']]
            g = set(s['gold_evidence_ids'])
            final = set(s['final_retrieved_ids'])
            if sid:
                check(final == set(by_step[sid][-1]['chunk_ids']), (q, sid))
            loc, ranks = location(sid, g, final, batches)
            alignment = ('matched' if sid else 'occurrence_shortfall'
                         if any(p['issue_type'] == e['issue_type'] for p in actual.values())
                         else 'type_absent')
            a = assessments.get(sid, {})
            qs.append(dict(query_id=q, expected_id=e['step_id'], issue=e['issue_type'],
                           objective=e['objective'], depends_on=e['depends_on'],
                           plan_types=[p['issue_type'] for p in actual.values()],
                           system_id=sid, alignment=alignment, location=loc,
                           gold=sorted(g), ranks=ranks, first_ids=s['initial_retrieval_ids'],
                           final_ids=s['final_retrieved_ids'], own_gold=sorted(g & final),
                           union_gold=sorted(g & union), missing_everywhere=sorted(g - {t[3] for t in ranks}),
                           initial_recall=s['initial_retrieval']['recall@5'],
                           final_recall=s['final_coverage']['recall'],
                           assessment=a.get('status'), relevant_gold=sorted(g.intersection(a.get('relevant_evidence_ids', []))),
                           attempts=len(by_step.get(sid, []))))
        steps.extend(qs)
        raw, target, pred = (r[k] for k in ('expected_outcome','expected_outcome_given_retrieved_evidence','adaptive_outcome'))
        ext = r['clarification_expected_but_unobservable']
        group = outcome(raw, target, pred, ext)
        misses = [s for s in qs if s['gold'] and not s['own_gold']]
        tags = sorted({s['alignment'] + '/' + s['location'] for s in misses})
        if ext:
            finding = 'external facts unavailable'
        elif raw == 'uncertainty' and pred == 'answer':
            finding = 'annotated factual uncertainty, supported plan'
        elif target == 'answer' and pred == 'uncertainty':
            finding = 'gold hit, uncertain assessment'
        elif group == 'raw_only':
            finding = 'supported plan, conditioned step miss'
        elif group == 'conditioned_only':
            finding = 'uncertain assessment, conditioned step miss'
        else:
            finding = 'agreement'
        queries.append(dict(query_id=q, category=r['category'], query=b['query'], kind=r['analysis_kind'],
                            raw=raw, conditioned=target, prediction=pred, group=group, finding=finding,
                            miss_tags=tags, missed_steps=[s['expected_id'] for s in misses],
                            external=ext, facts=r['required_user_facts'], rationale=b['rationale'],
                            plan=[p['issue_type'] for p in actual.values()],
                            statuses=[a['status'] for a in assessments.values()],
                            actions=r['selected_actions'], terminal=r['reasoning_state'],
                            baseline_ids=r['baseline_evidence_ids'], gold=sorted(gold),
                            first_ids=r['adaptive_initial_evidence_ids'], final_ids=r['adaptive_final_evidence_ids'],
                            baseline_hit=bool(gold.intersection(r['baseline_evidence_ids'])),
                            first_hit=bool(gold.intersection(r['adaptive_initial_evidence_ids'])),
                            final_hit=bool(gold & union), calls=len(batches),
                            frozen_stage=r['failure_stage'], trace_index=len(queries)))
    return queries, steps, calls, plans


def summarize(doc, tables):
    queries, steps, calls, plans = tables
    check(list(map(len, tables)) == [55, 62, 74, 60], 'unexpected denominators')
    check(len({q['query_id'] for q in queries}) == 55 and all(s['gold'] for s in steps), 'invalid sample')
    matched = [s for s in steps if s['system_id']]
    matrices = {}
    for label in ['raw', 'conditioned', 'comparable']:
        rows = [q for q in queries if label != 'comparable' or not q['external']]
        pairs = [(q['raw' if label == 'raw' else 'conditioned'], q['prediction']) for q in rows]
        matrices[label] = matrix(pairs)
        if label != 'comparable':
            key = 'adaptive_outcome_confusion' + ('_vs_annotations' if label == 'raw' else '')
            check(matrices[label] == doc['metrics'][key], key)
        check((sum(a == b for a,b in pairs),len(rows)) ==
              {'raw':(43,55),'conditioned':(26,55),'comparable':(26,49)}[label], label)
    return dict(legal_review='pending', benchmark_sha256=doc['benchmark_sha256'],
                verified_phase16_metrics=doc['metrics'], matrices=matrices,
                groups=Counter(q['group'] for q in queries), findings=Counter(q['finding'] for q in queries),
                steps=Counter(s['alignment']+'/'+s['location'] for s in steps),
                matched_means={key:mean(s[key] for s in matched) for key in ['initial_recall','final_recall']},
                paired_hits=Counter(f"{int(q['baseline_hit'])}/{int(q['first_hit'])}" for q in queries if q['gold']),
                categories={k:Counter(q['group'] for q in queries if q['category']==k)
                            for k in sorted({q['category'] for q in queries})},
                call_count=len(calls), planned_steps=len(plans))


def csv_text(rows):
    buf = io.StringIO(newline='')
    writer = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator='\n')
    writer.writeheader()
    for row in rows:
        writer.writerow({k:json.dumps(v, sort_keys=True, ensure_ascii=False) if isinstance(v,(dict,list))
                         else v for k,v in row.items()})
    return buf.getvalue()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--create', action='store_true', help='Create a new export. Refuses existing directory.')
    args = parser.parse_args()
    subprocess.run([sys.executable, '-B', str(HERE.parent/'phase17a/verify.py')], check=True)
    items = json.loads((DATA/'reasoning_queries.json').read_bytes())['items']
    doc = json.loads(TRACE.read_bytes())
    tables = analyze(items, doc['per_query'])
    summary = summarize(doc, tables)
    exports = {name+'.csv':csv_text(rows) for name, rows in
               zip(['queries','steps','calls','plans'], tables, strict=True)}
    exports['summary.json'] = json.dumps(summary, indent=2, sort_keys=True)+'\n'
    dest = HERE/'export'
    if args.create:
        dest.mkdir()
    for name, content in exports.items():
        path = dest/name
        if args.create:
            with path.open('xb') as f:
                f.write(content.encode())
        else:
            check(path.read_bytes() == content.encode(), name)
    print('Verified 55 queries, 62 expected steps, 74 calls, 60 planned steps')
    print(summary['steps'], summary['groups'], summary['matched_means'], summary['paired_hits'])


if __name__ == '__main__':
    main()
