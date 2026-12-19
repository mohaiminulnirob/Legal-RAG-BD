"""Offline comparison. Default invocation verifies exports without writing."""
import argparse
import ast
import csv
import io
import json
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean
import subprocess
import sys

from alignment import Step, align

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BENCH = ROOT / 'data/benchmark'
MODES = ('exact', 'compatible', 'text', 'pool')


def read():
    items = json.loads((BENCH/'reasoning_queries.json').read_bytes())['items']
    trace = json.loads((BENCH/'reasoning/results/phase16_comparison_corrected.json').read_bytes())
    return items, trace


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def source_objectives():
    # Objective strings are not stored in the comparison JSON.
    names = dict(OFFENCE='offence', PUNISHMENT='punishment', EXCEPTION='exception_or_defence',
                 PROCEDURAL='procedural_rule', PROVISION='statutory_provision', LEGAL_RULE='legal_rule')
    tree = ast.parse((ROOT/'src/reasoning/planner.py').read_text(encoding='utf-8-sig'))
    result = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Tuple) and node.elts and isinstance(node.elts[0], ast.Attribute):
            if node.elts[0].attr in names:
                result[names[node.elts[0].attr]] = ast.literal_eval(node.elts[1])
    require(len(result) == 6, result)
    return result


def project(b, r, templates):
    expected = [Step(s['step_id'], s['issue_type'], s['objective'])
                for s in b['expected_reasoning_steps']]
    planned = [Step(s['step_id'], s['issue_type'], templates[s['issue_type']])
               for s in r['planned_steps']]
    return b['query'], expected, planned


def score(gold, ids):
    gold, ids = set(gold), set(ids)
    n = len(gold & ids)
    return (n/len(gold) if gold else 0, n/len(ids) if ids else 0, int(n > 0))


def conditioned(raw, hits):
    return 'uncertainty' if raw == 'answer' and not all(hits) else raw


def csv_data(rows):
    buf = io.StringIO(newline='')
    writer = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue()


def evaluate(items, trace):
    templates = source_objectives()
    cases = list(zip(items, trace['per_query'], strict=True))
    # Compute all assignments before touching gold, retrieved IDs or decisions.
    assignments = [{m:align(m, *project(b,r,templates)) for m in MODES[:-1]} for b,r in cases]
    steps, queries = [], []
    for (b,r), mappings in zip(cases, assignments, strict=True):
        q = b['query_id']
        require(q == r['query_id'], q)
        frozen = {s['benchmark_step_id']:s for s in r['per_step_evidence']}
        last = {c['step_id']:set(c['chunk_ids']) for c in r['retrieval_cost']['phase14_adaptive']['calls']}
        union = set(r['adaptive_final_evidence_ids'])
        require(set(last) == {s['step_id'] for s in r['planned_steps']}, q)
        for c in r['retrieval_cost']['phase14_adaptive']['calls']:
            require(set(c['chunk_ids']) <= last[c['step_id']], (q,'non-nested calls'))
        for a in r['assessments']:
            require(a['evidence_count'] == len(last[a['step_id']]), (q,'attachment count'))
        require(set().union(*last.values()) == union, q)
        hits = {m:[] for m in MODES}
        for e in b['expected_reasoning_steps']:
            key = e['step_id']
            s = frozen[key]
            gold = {x['chunk_id'] for x in e['relevant_evidence']}
            require(gold and gold == set(s['gold_evidence_ids']), (q,key))
            row = dict(query_id=q, expected=key, issue=e['issue_type'], objective=e['objective'],
                       plan=' | '.join(p['step_id']+' '+p['issue_type'] for p in r['planned_steps']),
                       gold_count=len(gold))
            for m in MODES:
                sid, reason = mappings.get(m,{}).get(key,('', 'unresolved'))
                if m == 'exact':
                    require((sid or None) == s['system_step_id'] and
                            last.get(sid,set()) == set(s['final_retrieved_ids']), (q,key))
                if m != 'pool':
                    row[m+'_id'], row[m+'_basis'] = sid, reason
                ids = union if m == 'pool' else last.get(sid,set())
                rec, prec, hit = score(gold, ids)
                hits[m].append(hit)
                row.update({m+'_recall':rec, m+'_precision':prec, m+'_hit':hit})
            steps.append(row)
        raw, pred = b['expected_outcome'], r['adaptive_outcome']
        qr = dict(query_id=q, raw=raw, prediction=pred, external=r['clarification_expected_but_unobservable'])
        for m in MODES:
            target = conditioned(raw, hits[m])
            qr[m+'_target'] = target
            qr[m+'_correct'] = int(target == pred)
        require(qr['exact_target'] == r['expected_outcome_given_retrieved_evidence'], q)
        queries.append(qr)
    require((len(steps),len(queries)) == (62,55), 'denominator drift')
    metrics, confusion = [], {}
    for m in MODES:
        aligned = sum(bool(s[m+'_id']) for s in steps) if m != 'pool' else None
        comparable = [q for q in queries if not q['external']]
        correct = sum(q[m+'_correct'] for q in queries)
        comp = sum(q[m+'_correct'] for q in comparable)
        counts = defaultdict(Counter)
        for q in queries:
            counts[q[m+'_target']][q['prediction']] += 1
        confusion[m] = counts
        metrics.append(dict(mode=m, aligned=aligned, coverage=aligned/len(steps) if aligned is not None else None,
                            recall=mean(s[m+'_recall'] for s in steps),
                            precision=mean(s[m+'_precision'] for s in steps),
                            hits=sum(s[m+'_hit'] for s in steps), hit_rate=mean(s[m+'_hit'] for s in steps),
                            correct=correct, accuracy=correct/len(queries),
                            comparable_correct=comp, comparable_accuracy=comp/len(comparable),
                            changed_targets=sum(q[m+'_target']!=q['exact_target'] for q in queries),
                            gained=sum(q[m+'_correct']>q['exact_correct'] for q in queries),
                            lost=sum(q[m+'_correct']<q['exact_correct'] for q in queries)))
    old = trace['metrics']
    require(confusion['exact'] == old['adaptive_outcome_confusion'], 'matrix drift')
    for name, field in [('recall','mean_recall'),('precision','mean_precision'),('hit_rate','hit_rate')]:
        require(abs(metrics[0][name]-old['per_step_final_coverage'][field]) < 1e-12, field)
    return {'steps.csv':csv_data(steps), 'queries.csv':csv_data(queries),
            'metrics.csv':csv_data(metrics), 'matrices.json':json.dumps(confusion,indent=2,sort_keys=True)+'\n'}


def main():
    from package import review
    parser = argparse.ArgumentParser()
    parser.add_argument('--create', action='store_true')
    args = parser.parse_args()
    subprocess.run([sys.executable,'-B',str(HERE.parent/'phase17b/analyze.py')],check=True)
    items, trace = read()
    files = evaluate(items, trace)
    print(files['metrics.csv'])
    files.update(review(items, trace))
    output = HERE/'export'
    if args.create:
        output.mkdir()
    for name, value in files.items():
        path = output/name
        data = value.encode('utf-8')
        if args.create:
            with path.open('xb') as f:
                f.write(data)
        else:
            require(path.read_bytes() == data, name)
    print('Verified', len(files), 'files')


if __name__ == '__main__':
    main()
