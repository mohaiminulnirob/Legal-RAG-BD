import sys
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE/'phase18c1'))
from score import *
"""Single worker. Check actual server limits, pause on exhausted daily allowance."""
from generate import B,GROQ_BASE_URL,hashlib,time
import os
from dotenv import load_dotenv
from openai import OpenAI
from collections import deque

def queue():
    # Round robin through strata in first-seen order within the development set.
    groups=defaultdict(deque)
    for i in json.loads(BENCH.read_bytes())['items']:
        groups[i['category']].append(i['query_id'])
    jobs=lines(B/'requests.jsonl')
    while any(groups.values()):
        for bucket in groups.values():
            if bucket:
                q=bucket.popleft()
                yield from (j for j in jobs if j['id'].startswith(q+'_'))

def run():
    load_dotenv()
    client=OpenAI(api_key=os.environ['GROQ_API_KEY'],base_url=GROQ_BASE_URL,max_retries=0,timeout=75)
    dest=B/'live'
    for j in queue():
        req=j['request']
        key=hashlib.sha256(json.dumps(req,sort_keys=True).encode()).hexdigest()
        lock=dest/(key+'.attempt')
        if lock.exists():continue
        if len(list(dest.glob('*.attempt')))>=220:break
        lock.touch(exist_ok=False)
        start=time.perf_counter()
        try:
            result=client.responses.with_raw_response.create(**req)
            response=result.parse()
            headers={k:v for k,v in result.headers.items() if k.startswith('x-ratelimit')}
            record=dict(raw=response.model_dump(mode='json'),text=response.output_text,seconds=time.perf_counter()-start,cost_usd=0,limits=headers)
        except Exception as exc:
            record=dict(error=type(exc).__name__,seconds=time.perf_counter()-start,status=getattr(exc,'status_code',None))
            if record['status']==429:
                record['retry_after']=exc.response.headers.get('retry-after')
                record['limit']=str(getattr(exc,'message','')).split('organization')[0][:120]
        save(dest/(key+'.json'),json.dumps(record))
        print(j['id'],record.get('error',record.get('limits')),flush=True)
        if 'error' in record:break
        if int(headers.get('x-ratelimit-remaining-requests','1'))<1:break
        rpm=int(headers.get('x-ratelimit-limit-requests','100'))
        tpm=int(headers.get('x-ratelimit-limit-tokens','8000'))
        time.sleep(max(6.2,62*response.usage.total_tokens/min(8000,tpm))-min(6,time.perf_counter()-start))
if __name__=='__main__' and sys.argv[1:]==['--confirmed-free']:run()
