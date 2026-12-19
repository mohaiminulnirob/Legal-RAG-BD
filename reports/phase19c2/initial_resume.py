"""Resume only unseen pilot requests after a permanent per-request 400. No payload changes."""
from study import *
from dotenv import dotenv_values
from openai import OpenAI

def main():
    locked()
    budget=75000
    last=None
    todo={}
    for j in {j['key']:j for j in plan('pilot') if not j['local']}.values():
        rec=receipt(j)
        if not rec:
            todo[j['key']]=j
            continue
        require('raw' in rec or rec.get('status')==400,'unresolved failure')
        budget-=rec['raw']['usage']['total_tokens'] if 'raw' in rec else 10000
        if not last or last['start']<rec['start']:last=rec
    if not todo:return
    secret=dotenv_values(ROOT/'.env',interpolate=False)['GROQ_API_KEY']
    client=OpenAI(api_key=secret,base_url='https://api.groq.com/openai/v1',timeout=90,max_retries=0)
    for k,j in todo.items():
        if budget<10000:return
        if last:
            dt=(datetime.now(timezone.utc)-datetime.fromisoformat(last['start'])).total_seconds()-last['seconds']
            time.sleep(max(0,61-dt))
        (HERE/'cache'/(k+'.attempt')).touch(exist_ok=False)
        start=time.perf_counter()
        now=datetime.now(timezone.utc).isoformat()
        try:
            wire=client.chat.completions.with_raw_response.create(**j['task'])
            raw=wire.parse().model_dump(mode='json')
            record=dict(raw=raw)
            h=wire.headers
        except Exception as exc:
            h=getattr(getattr(exc,'response',None),'headers',{})
            record=dict(error=type(exc).__name__,status=getattr(exc,'status_code',None),retry_after=h.get('retry-after'))
            if record['status']==400:record['details']=getattr(exc,'body',None)
        headers={a:b for a,b in h.items() if a.startswith('x-ratelimit')}
        record.update(limits=headers,key=k,stage='pilot',start=now,seconds=time.perf_counter()-start,usd=0)
        require(secret not in json.dumps(record),'sensitive data')
        save(HERE/'cache'/(k+'.json'),record)
        print(j['id'],record.get('error','received'),flush=True)
        if 'error' in record:
            if record.get('status')!=400 or record.get('retry_after'):return
            budget-=10000
        else:
            if not raw.get('usage'):return
            budget-=raw['usage']['total_tokens']
        if int(headers.get('x-ratelimit-remaining-requests','0'))<=0:return
        last=record
if __name__=='__main__' and sys.argv[1:]==['--confirmed-free']:main()
