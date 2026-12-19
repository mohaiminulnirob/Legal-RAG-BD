"""Coordinator CLI. Artifacts are private, create-only and externally hash-pinned."""
import argparse
import json
import re
from pathlib import Path

from jsonschema import Draft202012Validator
from review import (HERE, TRACE, BENCH, check, sha, inputs, key, load, validate, compare)


def write(path, obj):
    data = (json.dumps(obj,ensure_ascii=False,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    with path.open('xb') as f:
        f.write(data)
    print('SHA256',sha(data))


def build(stage, version, sheets, context, parent=None):
    check(re.fullmatch(r'[1-9][0-9]*\.[0-9]+\.[0-9]+',version),'version must be major.minor.patch')
    check((stage=='A') == (parent is None),'B must cite a locked A')
    check(len(sheets)==3,'two independent sheets plus one adjudication required')
    for s in sheets:
        check(s['rows']==validate(stage,s['rows'],context),'noncanonical sheet')
    left,right,final = [s['rows'] for s in sheets]
    codes = [sheet[0]['reviewer'].casefold() for sheet in (left,right,final)]
    check(len(set(codes))==3,'use distinct reviewers and adjudicator')
    for a,b,j in zip(left,right,final,strict=True):
        check(j['date']>=max(a['date'],b['date']), f'{key(j)} adjudication predates input')
        if stage=='B':
            check(j['notes'],f'{key(j)} adjudication rationale required in notes')
    obj = dict(schema_version='1.0', stage=stage, version=version, source=sha(TRACE.read_bytes()),
               benchmark=sha(BENCH.read_bytes()), prior_manifest=sha((HERE/'prior.sha256').read_bytes()),
               parent_A=parent, sheets=sheets, attestation='independent_review_and_adjudication_recorded')
    if stage=='A':
        obj['mapping'] = [{k:r[k] for k in ('query_id','expected_id','system_id','relation')} for r in final]
    schema = json.loads((HERE/'mapping.schema.json').read_bytes())
    Draft202012Validator(schema).validate(obj)
    return obj


def pinned(path, digest, context):
    raw = path.read_bytes()
    check(sha(raw)==digest,'pin mismatch')
    obj = json.loads(raw)
    check(obj['stage']=='A','expected frozen A')
    check(obj==build('A',obj['version'],obj['sheets'],context),'inconsistent mapping or provenance')
    return obj


def main():
    p = argparse.ArgumentParser()
    p.add_argument('action',choices=['import','compare','freeze'])
    p.add_argument('stage',choices=['A','B'])
    p.add_argument('forms',nargs='+',type=Path)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--version')
    p.add_argument('--attest-reviewed',action='store_true')
    p.add_argument('--lock',type=Path)
    p.add_argument('--pin')
    args = p.parse_args()
    count = {'import':1,'compare':2,'freeze':3}[args.action]
    check(len(args.forms)==count, f'need {count} raw CSV form(s)')
    context = inputs()
    if args.stage=='B':
        check(args.lock and args.pin,'provide frozen A --lock and --pin')
        locked = pinned(args.lock,args.pin,context)
    else:
        check(not args.lock and not args.pin,'A does not use B inputs or a parent')
    sheets = [load(args.stage,path,context) for path in args.forms]
    if args.stage=='B':
        last = max(r['date'] for r in locked['sheets'][2]['rows'])
        check(all(r['date']>=last for s in sheets for r in s['rows']),'B predates A adjudication')
    if args.action=='import':
        obj = dict(stage=args.stage,parent_A=args.pin,**sheets[0])
    elif args.action=='compare':
        obj = dict(stage=args.stage,parent_A=args.pin,source_hashes=[s['source_sha256'] for s in sheets],
                   **compare(args.stage,sheets[0]['rows'],sheets[1]['rows']))
    else:
        check(args.attest_reviewed and args.version,'freeze requires version and coordinator attestation')
        obj = build(args.stage,args.version,sheets,context,args.pin)
        check(args.out.name==f'{args.stage}-{args.version}.json','use STAGE-version.json')
    write(args.out,obj)


if __name__=='__main__':
    main()
