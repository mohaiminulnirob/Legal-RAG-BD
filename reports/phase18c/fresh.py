"""Stage B: four arms, cyclic order, a shared warmed model and read-only BM25 payload."""
import argparse
from functools import partial, lru_cache
import os
import platform
import shutil
import subprocess
import tempfile
import time
from unittest.mock import patch
from fixed import HERE,ROOT,PLANS,assess,assess_step,check,digest,BENCH,verify_manifest,json,sys,Path
from run import execute
from experimental import build_reasoning_plan,experimental_plan

CHECKERS=('original','specific')


def worker(dest,db):
    import torch
    import importlib.metadata as md
    from src.reasoning import orchestrator
    from src.retrieval import bm25,hybrid,dense
    torch.set_num_threads(2)
    model=dense.create_embedding_model()
    count=dense.get_collection(db).count()
    check(count==35630,'collection')
    index=ROOT/'data/processed/bm25_index.pkl'
    search=partial(hybrid.search,dense_database=db,bm25_index=index,model=model)
    arms=[(p,c) for p in PLANS for c in CHECKERS]
    questions=[(x['query_id'],x['query']) for x in json.loads(BENCH.read_bytes())['items']]
    check(len(questions)==len(dict(questions))==55,'questions')
    # Only index deserialization is cached. Both branches always search and fuse afresh.
    with patch.object(bm25,'load_index',lru_cache(maxsize=1)(bm25.load_index)), (dest/'runs.jsonl').open('x',encoding='utf8') as f:
        search('legal rule',top_k=5,candidate_k=20)
        for i,(qid,query) in enumerate(questions):
            row=dict(query_id=qid,query=query,arms={})
            shift=i%4
            for p,c in arms[shift:]+arms[:shift]:
                checker=assess_step if c=='original' else assess
                planner=build_reasoning_plan if p=='control' else experimental_plan
                sources=[]
                def audit(step):
                    start=time.perf_counter()
                    verdict=checker(step)
                    elapsed=time.perf_counter()-start
                    sources.append(dict(step_id=step.step_id,seconds=elapsed,records=[
                        {k:r.get(k) for k in ('chunk_id','source_file','section_id','bm25_rank','dense_rank','rrf_score')}
                        for r in step.evidence]))
                    return verdict
                with patch.object(orchestrator,'assess_step',audit):
                    r=execute(query,planner,search,model)
                check(orchestrator.assess_step is assess_step,'restore scorer')
                check(len(sources)==len(r['calls']),'audit')
                row['arms'][p+'_'+c]=dict(r,provenance=sources)
            print(json.dumps(row),file=f,flush=True)
            print(qid,flush=True)
    meta=dict(collection=count,python=platform.python_version(),threads=torch.get_num_threads(),
              model=dense.MODEL_NAME,versions={k:md.version(k) for k in ('torch','sentence-transformers','chromadb','rank-bm25')},
              snapshots={str(f.relative_to(ROOT)):digest(f) for f in sorted((ROOT/'data/model_cache/models--BAAI--bge-small-en-v1.5/snapshots').rglob('*')) if f.is_file()},
              benchmark=digest(BENCH),files={p.name:digest(p) for p in
              (HERE/'checker.py',HERE/'fresh.py',HERE/'fixed.py',HERE/'stage_a.jsonl',HERE/'prior.sha256',dest/'runs.jsonl')})
    (dest/'manifest.json').write_text(json.dumps(meta,indent=2),encoding='utf8')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    dest=args.output.resolve()
    verify_manifest(HERE/'prior.sha256')
    verify_manifest(HERE.parent/'phase17a/baseline.sha256')
    check((HERE/'stage_a.jsonl').exists(),'run fixed assessment first')
    dest.mkdir()
    os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',ANONYMIZED_TELEMETRY='False',
                      TOKENIZERS_PARALLELISM='false',PYTHONHASHSEED='0')
    with tempfile.TemporaryDirectory(dir=ROOT/'.tmp_test',prefix='phase18c_') as tmp:
        db=shutil.copytree(ROOT/'chroma_db',Path(tmp)/'chroma_db')
        for f in db.rglob('*'):
            if f.is_file():
                check(digest(f)==digest(ROOT/'chroma_db'/f.relative_to(db)),f.name)
        subprocess.run([sys.executable,'-B','-c',
            'import sys;from pathlib import Path;sys.path.insert(0,sys.argv[1]);from fresh import worker;worker(Path(sys.argv[2]),Path(sys.argv[3]))',
            str(HERE),str(dest),str(db)],cwd=ROOT,check=True)
