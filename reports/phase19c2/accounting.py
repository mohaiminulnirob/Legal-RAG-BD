"""Operational reservation against a free allowance. A reservation is not usage."""
from study import *
from math import ceil

def reserve(x):
    if x.get('raw'):return x['raw']['usage']['total_tokens']
    h=x.get('limits',{})
    if x.get('status')!=400 or 'x-ratelimit-remaining-tokens' not in h:return 10000
    rate=int(h['x-ratelimit-limit-tokens'])
    remaining=int(h['x-ratelimit-remaining-tokens'])
    require(0<=remaining<=rate,'capacity')
    return rate-remaining+ceil((x['seconds']+1)*rate/60)+CAP

if __name__=='__main__':
    rows=[]
    for j in {j['key']:j for j in plan('pilot') if not j['local']}.values():
        x=receipt(j)
        if x and 'start' in x:
            rows.append(dict(key=j['key'],start=x['start'],metered=bool(x.get('raw')),reserved=reserve(x)))
    print(len(rows),sum(r['reserved'] for r in rows),75000-sum(r['reserved'] for r in rows))
    if sys.argv[1:]==['save']:
        require(len(rows)==15,'unexpected attempt count')
        save(HERE/'reservations.json',rows)
