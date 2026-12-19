import sys, re
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE/'phase18c'))
from fixed import assess_step, assess
from checker import evidence_rule,S

def target(step):
    old=assess_step(step)
    if tuple(step.required_evidence_types)!=('relevant_legal_rule',):
        return old
    profile=evidence_rule(step)
    if not profile:
        return old
    new=assess(step)
    if new.status!=S.SUPPORTED:
        return old
    # Require both objective facets even if a numbered reference matched.
    for doc in step.evidence:
        if doc.get('chunk_id') in new.relevant_evidence_ids:
            if not all(re.search(p,doc['section_content'],re.I) for p in profile[2:]):
                return old
    return new

if __name__=='__main__':
    import fixed,json
    from unittest.mock import patch
    from fresh import worker
    import tempfile,shutil,os,subprocess
    here=BASE/'phase18c1'
    if len(sys.argv)>2:
        with patch('fresh.CHECKERS',('target',)),patch('fresh.assess',target):
            worker(Path(sys.argv[1]),Path(sys.argv[2]))
    else:
        dest=Path(sys.argv[1])
        dest.mkdir()
        with patch('fixed.assess',target):
            rows=fixed.fixed()
        (dest/'fixed.jsonl').write_bytes(rows.encode())
        os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',ANONYMIZED_TELEMETRY='False',TOKENIZERS_PARALLELISM='false',PYTHONHASHSEED='0')
        with tempfile.TemporaryDirectory(dir=fixed.ROOT/'.tmp_test') as t:
            db=shutil.copytree(fixed.ROOT/'chroma_db',Path(t)/'db')
            subprocess.run([sys.executable,'-B',__file__,str(dest),str(db)],check=True)
