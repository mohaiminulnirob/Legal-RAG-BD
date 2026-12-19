"""Fresh Phase 14 versus opt-in Phase 18A. Invoke from project root."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tempfile
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0,str(ROOT))
BENCH = ROOT/'data/benchmark/reasoning_queries.json'


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def execute(query, planner, search, model):
    from src.analysis.query_analyzer import analyze_query
    from src.reasoning.execution_state import ExecutionState
    from src.reasoning.orchestrator import orchestrate
    start = time.perf_counter()
    analysis = analyze_query(query)
    plan = planner(analysis)
    planning = time.perf_counter()-start
    calls = []
    def record(text, **kw):
        t = time.perf_counter()
        records = search(text, **kw)
        calls.append(dict(query=text,top_k=kw['top_k'],candidate_k=kw['candidate_k'],
                          seconds=time.perf_counter()-t,chunk_ids=[x['chunk_id'] for x in records]))
        return records
    state = ExecutionState.start(plan,query=query,max_retrieval_attempts=2,max_clarification_attempts=1)
    result = orchestrate(state=state,search_fn=record,retrieval_model=model)
    elapsed = time.perf_counter()-start
    for c,d in zip(calls,result.state.selected_actions,strict=True):
        c['step_id'] = d.step_id
        step = next(s for s in plan.steps if s.step_id==d.step_id)
        if c['query']!=step.retrieval_query:
            raise ValueError('call attribution mismatch')
    steps = []
    for step in result.state.plan.steps:
        s = step.to_dict()
        s['evidence'] = [{k:x.get(k) for k in ('chunk_id','bm25_rank','dense_rank','rrf_score')}
                         for x in step.evidence]
        steps.append(s)
    return dict(steps=steps,calls=calls,kind=analysis.kind.value,status=result.status.value,
                assessments=[a.to_dict() for a in result.state.assessments],
                decisions=[d.to_dict() for d in result.state.selected_actions],
                seconds=elapsed,planning_seconds=planning)


def worker(dest, db):
    from functools import partial
    import importlib.metadata as md
    import torch
    from experimental import experimental_plan, build_reasoning_plan
    from src.retrieval import hybrid,dense
    torch.set_num_threads(2)
    model = dense.create_embedding_model()
    collection = dense.get_collection(db)
    if collection.count()!=35630:
        raise ValueError(collection.count())
    search = partial(hybrid.search,dense_database=db,bm25_index=ROOT/'data/processed/bm25_index.pkl')
    # Warm up only the runtime, never cache retrieval results.
    search('legal rule',top_k=5,candidate_k=20,model=model)
    entries = [(x['query_id'],x['query']) for x in json.loads(BENCH.read_bytes())['items']]
    if len(entries)!=55 or len(dict(entries))!=55:
        raise ValueError('benchmark size')
    arms = [('control',build_reasoning_plan),('experimental',experimental_plan)]
    with (dest/'pairs.jsonl').open('x',encoding='utf8') as out:
        for i,(qid,query) in enumerate(entries):
            pair = dict(query_id=qid,query=query)
            for name,planner in arms[::1 if i%2==0 else -1]:
                pair[name] = execute(query,planner,search,model)
            print(qid,flush=True)
            print(json.dumps(pair,ensure_ascii=False),file=out,flush=True)
    info = dict(python=platform.python_version(),machine=platform.machine(),threads=torch.get_num_threads(),
                versions={k:md.version(k) for k in ('chromadb','torch','sentence-transformers','rank-bm25')},
                model=dense.MODEL_NAME,collection=collection.count(),benchmark=digest(BENCH),
                files={p.name:digest(p) for p in (HERE/'experimental.py',HERE/'run.py',dest/'pairs.jsonl')},
                protected_manifest=digest(HERE.parent/'phase17a/baseline.sha256'),
                snapshots={str(f.relative_to(ROOT)):digest(f) for f in sorted((ROOT/'data/model_cache/models--BAAI--bge-small-en-v1.5/snapshots').rglob('*')) if f.is_file()})
    (dest/'manifest.json').write_text(json.dumps(info,indent=2),encoding='utf8')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('output',type=Path)
    args = parser.parse_args()
    dest = args.output.resolve()
    dest.mkdir()
    os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',ANONYMIZED_TELEMETRY='False',
                      TOKENIZERS_PARALLELISM='false',PYTHONHASHSEED='0')
    with tempfile.TemporaryDirectory(dir=ROOT/'.tmp_test',prefix='phase18a_') as tmp:
        db = shutil.copytree(ROOT/'chroma_db',Path(tmp)/'chroma_db')
        for d,name in (x.split('  ',1) for x in (HERE.parent/'phase17a/baseline.sha256').read_text().splitlines()):
            if name.startswith('chroma_db/') or name in ['data/processed/bm25_index.pkl','data/benchmark/reasoning_queries.json']:
                if digest((Path(tmp) if name.startswith('chroma_db/') else ROOT)/name)!=d:
                    raise ValueError(name)
        subprocess.run([sys.executable,'-B','-c',
            'import sys;from pathlib import Path;sys.path.insert(0,sys.argv[1]);from run import worker;worker(Path(sys.argv[2]),Path(sys.argv[3]))',
            str(HERE),str(dest),str(db)],cwd=ROOT,check=True)


if __name__=='__main__':
    main()
