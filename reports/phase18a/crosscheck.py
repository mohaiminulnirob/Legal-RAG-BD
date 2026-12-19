"""Read-only consistency check through Phase 16's unchanged score_comparison."""
import json
import math
from pathlib import Path
import sys
from types import SimpleNamespace as NS
from run import BENCH
from compare import ARMS,check
from src.evaluation.reasoning_comparison import score_comparison
from src.reasoning.orchestrator import OrchestrationStatus
from src.reasoning.next_action import NextAction


def adapter(run):
    steps = [NS(**dict(s,issue_type=NS(value=s['issue_type']))) for s in run['steps']]
    actions = [NS(step_id=d['step_id'],action=NextAction(d['action']),to_dict=d.copy) for d in run['decisions']]
    assessments = [NS(step_id=a['step_id'],to_dict=a.copy) for a in run['assessments']]
    return NS(status=OrchestrationStatus(run['status']),analysis=NS(kind=NS(value=run['kind'])),
              state=NS(plan=NS(steps=steps),selected_actions=actions,assessments=assessments))


def verify(dest):
    items=json.loads(BENCH.read_bytes())['items']
    frozen=json.loads((BENCH.parent/'reasoning/results/phase16_comparison_corrected.json').read_bytes())
    # Phase 8 is a required argument only. No Phase 8 results enter the Phase 18A comparison.
    baseline={r['query_id']:r['baseline_evidence_ids'] for r in frozen['per_query']}
    rows=list(map(json.loads,(dest/'pairs.jsonl').read_bytes().splitlines()))
    summary=json.loads((dest/'summary.json').read_bytes())
    for arm in ARMS:
        data={r['query_id']:adapter(r[arm]) for r in rows}
        calls={r['query_id']:r[arm]['calls'] for r in rows}
        m=score_comparison(items,baseline,data,adaptive_calls=calls,k=5)['metrics']
        got=summary['exact'][arm]
        for src,field in [('adaptive_outcome_accuracy','accuracy'),
                          ('adaptive_outcome_accuracy_information_comparable','comparable_accuracy'),
                          ('adaptive_outcome_confusion','confusion')]:
            check(m[src]==got[field],(arm,field))
        for part, expected in [('steps',m['per_step_final_coverage']),('queries',m['final_evidence_coverage']),
                               ('initial_steps',m['per_step_initial_retrieval']),
                               ('initial_queries',m['initial_retrieval']['phase14_adaptive'])]:
            suffix='@5' if part.startswith('initial') else ''
            for k,v in [('recall','mean_recall'),('precision','mean_precision'),('hit','hit_rate')]:
                check(math.isclose(expected[v+suffix],got[part][k],abs_tol=1e-12),(arm,part,k))
        cost=m['adaptive_retrieval_cost']
        check((cost['total_calls'],cost['total_records_returned'],cost['total_unique_records_returned'])==
              (got['calls'],got['returned'],got['unique']),arm)
        print(arm,'exact evidence, confusion, accuracy and cost verified with original scorer')


if __name__=='__main__':
    verify(Path(sys.argv[1]))
