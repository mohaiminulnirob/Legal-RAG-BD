import sys
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE/'phase18c1'))
from score import *
from experimental import experimental_plan,build_reasoning_plan
from src.analysis.query_analyzer import analyze_query
from src.reasoning.execution_state import ExecutionState
from src.reasoning.orchestrator import orchestrate

def execute(query,system,search,model,*,state=None,replies=None):
    """Conventional retrieval or native adaptive result before common generation."""
    if system=='conventional':
        if state or replies:raise ValueError('single pass')
        return search(query,top_k=5,candidate_k=20,model=model)
    planner={'original':build_reasoning_plan,'candidate':experimental_plan}[system]
    plan=planner(analyze_query(query))
    if state is None:
        state=ExecutionState.start(plan,query=query,max_retrieval_attempts=2,max_clarification_attempts=1)
    elif state.query!=query or [(x.objective,x.retrieval_query,x.depends_on) for x in state.plan.steps]!=[(x.objective,x.retrieval_query,x.depends_on) for x in plan.steps]:
        raise ValueError('resume context mismatch')
    return orchestrate(state=state,search_fn=search,retrieval_model=model,clarification_answers=replies)

if __name__=='__main__':
    evaluate(BASE/'phase18g',((i,{k:a[k] for k in ('control_original','experimental_original')}) for i,a in data()))
