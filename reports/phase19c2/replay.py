from study import *
def replay():
    inputs={r['id']:r['src'] for r in plan('pilot')}
    out=[]
    for r in json.loads((R/'hosted19c/pilot_snapshot/ledger.json').read_bytes()):
        s=inputs[r['id']]
        a=v1.evaluate(r['text'],r['finish'],s)
        require((a['passed'],a['error'])==(r['passed'],r['error']),'drift')
        v=parse(r['text'])
        derived=limit(s,v['outcome'])
        try:
            v1.check(dict(v,limitation=derived),s)
            err=None
        except Invalid as e:err=str(e)
        out.append(dict(id=r['id'],original=a['error'],supplied=v['limitation'],derived=derived,after_limit_only=err,route=route(s)))
    require(len(out)==16,'ledger')
    return out
if __name__=='__main__':
    rows=replay()
    print(Counter(r['after_limit_only'] for r in rows))
    save(HERE/'offline.json',rows)
