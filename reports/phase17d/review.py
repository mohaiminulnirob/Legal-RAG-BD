"""Strict imports and paired agreement. No reviewer data is bundled."""
import csv
import hashlib
import io
import json
import re
from collections import Counter
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PACK = HERE.parent/'phase17c/export'
BENCH = ROOT/'data/benchmark/reasoning_queries.json'
TRACE = BENCH.parent/'reasoning/results/phase16_comparison_corrected.json'
SCOPE = {'scope_in','scope_out','scope_uncertain'}
RELATIONS = {'equivalent','partial','different','missing','ambiguous'}
ADEQUACY = {'adequate','partial','inadequate','uncertain'}
OUTCOMES = {'answer','clarify','uncertainty','out_of_scope'}


def check(ok, message):
    if not ok:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def verify_manifest(path):
    for line in path.read_text(encoding='utf-8-sig').splitlines():
        digest, name = line.split('  ',1)
        with (ROOT/name).open('rb') as f:
            check(hashlib.file_digest(f,'sha256').hexdigest() == digest, name)


def inputs():
    verify_manifest(HERE/'prior.sha256')
    pins = {name:digest for digest,name in (line.split('  ',1) for line in
            (HERE.parent/'phase17a/baseline.sha256').read_text().splitlines())}
    for f in (BENCH, TRACE):
        check(sha(f.read_bytes()) == pins[f.relative_to(ROOT).as_posix()], 'input drift')
    items = json.loads(BENCH.read_bytes())['items']
    trace = json.loads(TRACE.read_bytes())
    check(sha(BENCH.read_bytes()) == trace['benchmark_sha256'], 'benchmark drift')
    check(trace['run_status']=='complete' and len(items)==55, 'incomplete trace')
    plans = {}
    keys = {'A':[], 'B':[]}
    for b,r in zip(items,trace['per_query'],strict=True):
        q = b['query_id']
        check(q == r['query_id'] and q not in plans,q)
        plans[q] = {p['step_id'] for p in r['planned_steps']}
        keys['A'].extend((q,s['step_id']) for s in b['expected_reasoning_steps'])
        if not b['expected_reasoning_steps']:
            keys['A'].append((q,'scope'))
        keys['B'].append((q,''))
    return keys,plans


def fields(stage):
    with (PACK/f'{stage}_form.csv').open(encoding='utf-8-sig',newline='') as f:
        return next(csv.reader(f))


def key(row):
    return row['query_id'],row.get('expected_id','')


def validate_link(k, sid, rel, plans, used):
    check(rel in (SCOPE if k[1]=='scope' else RELATIONS), f'{k} relation')
    check(bool(sid)==(rel=='equivalent'), f'{k} mapping requires equivalence')
    if sid:
        check(sid in plans[k[0]] and (k[0],sid) not in used, f'{k} invalid or reused step')
        used.add((k[0],sid))


def validate(stage, rows, context):
    keys,plans = context
    names = set(fields(stage))
    optional = {'system_id','missing_or_extra'} if stage=='A' else {'disagreements','notes'}
    seen, used, ids = {},set(),set()
    for row in rows:
        check(set(row)==names and all(isinstance(x,str) and x==x.strip() and '\x00' not in x
                                      for x in row.values()), 'invalid columns or text')
        k = key(row)
        check(k in keys[stage] and k not in seen, f'unknown or duplicate {k}')
        for col in names-optional:
            check(row[col], f'{k} missing {col}')
        rid = row['reviewer']
        check(re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,63}',rid), f'{k} reviewer code')
        ids.add(rid)
        day = date.fromisoformat(row['date'])
        check(day.isoformat()==row['date'] and day<=date.today(), f'{k} expected nonfuture YYYY-MM-DD')
        if stage=='A':
            check(row['confidence'] in {'low','medium','high'}, f'{k} confidence')
            validate_link(k,row['system_id'],row['relation'],plans,used)
        else:
            check(row['annotation_adequacy'] in ADEQUACY, f'{k} adequacy')
            check(row['justified_response'] in OUTCOMES, f'{k} response')
        seen[k] = row
    check(len(ids)==1 and len(seen)==len(keys[stage]), 'one reviewer and full coverage required')
    return [seen[k] for k in keys[stage]]


def load(stage, path, context):
    data = path.read_bytes()
    reader = csv.DictReader(io.StringIO(data.decode('utf-8-sig'),newline=''), strict=True)
    check(reader.fieldnames == fields(stage), 'use original form header in original order')
    rows = []
    for row in reader:
        check(None not in row and None not in row.values(), 'CSV field count')
        rows.append({k:v.strip() for k,v in row.items()})
    return {'source_sha256':sha(data),'rows':validate(stage,rows,context)}


def ratio(a,b):
    return a/b if b else None


def categorical(pairs):
    """Unweighted Cohen kappa. Null for an empty sample or degenerate margins."""
    n = len(pairs)
    same = sum(x==y for x,y in pairs)
    left,right = Counter(x for x,y in pairs),Counter(y for x,y in pairs)
    expected = sum(left[x]*right[x] for x in left)
    return dict(n=n,agree=same,observed=ratio(same,n),chance=ratio(expected,n*n),
                kappa=ratio(n*same-expected,n*n-expected),
                cells=[[x,y,c] for (x,y),c in sorted(Counter(pairs).items())])


def mapping_agreement(pairs):
    l = sum(bool(a) for a,b in pairs)
    r = sum(bool(b) for a,b in pairs)
    common = sum(a==b and bool(a) for a,b in pairs)
    same = sum(a==b for a,b in pairs)
    return dict(n=len(pairs),exact_count=same,exact=ratio(same,len(pairs)),left=l,right=r,
                shared=common,link_f1=ratio(2*common,l+r),jaccard=ratio(common,l+r-common),
                linked=categorical([('yes' if a else 'no','yes' if b else 'no') for a,b in pairs]))


def compare(stage, left, right):
    pairs = list(zip(left,right,strict=True))
    check(all(key(a)==key(b) for a,b in pairs),'key mismatch')
    check(left[0]['reviewer'].casefold()!=right[0]['reviewer'].casefold(),'distinct reviewers required')
    cols = ['relation','system_id'] if stage=='A' else ['annotation_adequacy','justified_response']
    report = {}
    if stage=='A':
        steps = [(a,b) for a,b in pairs if a['expected_id']!='scope']
        report['mapping'] = mapping_agreement([(a['system_id'],b['system_id']) for a,b in steps])
        report['relation'] = categorical([(a['relation'],b['relation']) for a,b in steps])
        report['scope'] = categorical([(a['relation'],b['relation']) for a,b in pairs if a['expected_id']=='scope'])
    else:
        for col in cols:
            report[col] = categorical([(a[col],b[col]) for a,b in pairs])
    queue = []
    for a,b in pairs:
        diff = sorted(k for k in a if a[k]!=b[k] and k not in {'reviewer','date'})
        if diff:
            queue.append(dict(key=key(a),categorical=sorted(set(diff)&set(cols)),
                              other_fields=sorted(set(diff)-set(cols)),left=a,right=b))
    report['categorical_disagreements'] = sum(bool(x['categorical']) for x in queue)
    report['review_queue'] = queue
    return report
