"""Separate fixed-target diagnostic to expose changes caused by target switching."""
from collections import Counter
import csv
import json
from pathlib import Path
import argparse


def analyze_paths(folder):
    with (folder/'changes.csv').open(encoding='utf8',newline='') as f:
        rows=list(csv.DictReader(f))
    result={}
    for mode,planner in sorted({(r['mode'],r['planner']) for r in rows}):
        cases=[r for r in rows if r['planner']==planner and r['mode']==mode]
        if len(cases)!=55 or len({r['query_id'] for r in cases})!=55:
            raise ValueError('invalid cohort')
        def ids(test):
            return [r['query_id'] for r in cases if test(r)]
        result[mode+'_'+planner]=dict(
            original_matches=len(ids(lambda r:r['before']==r['original_target'])),
            new_vs_original_target=len(ids(lambda r:r['after']==r['original_target'])),
            new_vs_new_target=len(ids(lambda r:r['after']==r['specific_target'])),
            target_changes=ids(lambda r:r['original_target']!=r['specific_target']),
            decision_changes=ids(lambda r:r['before']!=r['after']),
            path_changes=ids(lambda r:r['path_changed']=='True'),
            raw_gains=ids(lambda r:r['delta_raw_correct']=='1'),
            raw_losses=ids(lambda r:r['delta_raw_correct']=='-1'),
            conditioned_gains=ids(lambda r:r['delta_correct']=='1'),
            conditioned_losses=ids(lambda r:r['delta_correct']=='-1'),
            retry_changes=Counter(r['delta_retries'] for r in cases))
    return json.dumps(result,indent=2,sort_keys=True)+'\n'


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('folder',type=Path)
    p.add_argument('--create',action='store_true')
    args=p.parse_args()
    dest=args.folder/'paths.json'
    data=analyze_paths(args.folder).encode()
    if args.create:
        with dest.open('xb') as f:
            f.write(data)
    elif dest.read_bytes()!=data:
        raise ValueError('path analysis drift')
    print('Verified',dest)
