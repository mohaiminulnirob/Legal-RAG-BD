import sys
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE/'phase18c1'))
from score import *
from fixed import ROOT
import os,shutil,tempfile,subprocess,time
from functools import lru_cache
from unittest.mock import patch
from experimental import build_reasoning_plan,experimental_plan
from src.analysis.query_analyzer import analyze_query

def schedule(query):
    yield 'single',[(query,5,20)]
    yield 'wide',[(query,15,60)]
    for name,fn in [('static14',build_reasoning_plan),('static18',experimental_plan)]:
        steps=fn(analyze_query(query)).steps
        n=len(steps)
        yield name,[(s.retrieval_query,15//n+(j<15%n),60//n+(j<60%n)) for j,s in enumerate(steps)]
        if name=='static18':
            yield 'no_adaptation',[(s.retrieval_query,5,20) for s in steps]

def worker(db,out):
    import torch
    from src.retrieval import bm25,hybrid,dense
    torch.set_num_threads(2)
    model=dense.create_embedding_model()
    check(dense.get_collection(db).count()==35630,'index')
    with patch.object(bm25,'load_index',lru_cache(1)(bm25.load_index)):
        for item in json.loads(BENCH.read_bytes())['items']:
            q=item['query']
            path=out/(item['query_id']+'.json')
            if path.exists():
                check(json.loads(path.read_bytes())['query']==q,'resume')
                continue
            cache={}
            arms={}
            for arm,jobs in schedule(q):
                arms[arm]=[]
                for text,k,b in jobs:
                    key=(text,k,b)
                    if key not in cache:
                        t=time.perf_counter()
                        docs=hybrid.search(text,top_k=k,candidate_k=b,dense_database=db,bm25_index=ROOT/'data/processed/bm25_index.pkl',model=model)
                        cache[key]=dict(query=text,top_k=k,candidate_k=b,seconds=time.perf_counter()-t,
                            records=[{key:d.get(key) for key in ('chunk_id','bm25_rank','dense_rank','rrf_score')} for d in docs])
                    arms[arm].append(cache[key])
            save(path,json.dumps(dict(query=q,arms=arms)))
            print(path.stem,flush=True)

if __name__=='__main__':
    out=Path(sys.argv[1])
    if len(sys.argv)>2:worker(Path(sys.argv[2]),out)
    else:
        out.mkdir(exist_ok=True)
        os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',ANONYMIZED_TELEMETRY='False',TOKENIZERS_PARALLELISM='false',PYTHONHASHSEED='0')
        with tempfile.TemporaryDirectory(dir=ROOT/'.tmp_test') as t:
            db=shutil.copytree(ROOT/'chroma_db',Path(t)/'db')
            subprocess.run([sys.executable,'-B',__file__,str(out),str(db)],check=True)
