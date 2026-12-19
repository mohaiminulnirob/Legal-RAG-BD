"""Phase 18A tests. No live model, network or index access."""
import json
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from run import BENCH,execute
from compare import compare,score,signature
from experimental import experimental_plan,build_reasoning_plan,MAX_STEPS
from src.analysis.query_analyzer import analyze_query
from src.reasoning.evidence_rules import requirements_for


def plan(text):
    return experimental_plan(analyze_query(text))


class PlannerTests(unittest.TestCase):
    def test_distinct_same_type(self):
        p = plan('Which rules govern a contract with an underage party induced by fraud and unlawful consideration?')
        self.assertGreaterEqual(len(p.steps),3)
        self.assertEqual(len({s.issue_type for s in p.steps[:3]}),1)
        self.assertEqual(len({s.retrieval_query for s in p.steps}),len(p.steps))
        self.assertEqual(len({s.objective for s in p.steps}),len(p.steps))

    def test_dependencies_and_requirements(self):
        p = plan('Is an agreement binding if a minor was forced to sign and consideration was unlawful?')
        self.assertEqual(len(p.steps),4)
        self.assertEqual(p.steps[-1].depends_on,tuple(s.step_id for s in p.steps[:-1]))
        for step in p.steps:
            self.assertTrue(requirements_for(step))

    def test_duplicate_cues(self):
        p = plan('Does pressure, coercion or fraud affect a minor with limited capacity entering a contract?')
        self.assertEqual(len(p.steps),2)
        self.assertEqual([s.step_id for s in p.steps],['step_1','step_2'])

    def test_proof(self):
        p = plan('Can police prove an admission if it resulted in recovery of stolen goods after a threat?')
        self.assertEqual(len(p.steps),3)
        self.assertEqual(p.steps[1].depends_on,('step_1',))
        self.assertEqual(len({s.issue_type for s in p.steps}),1)

    def test_procedure(self):
        p = plan('Can police seek remand after a warrantless arrest and how can I seek bail?')
        self.assertEqual(len(p.steps),3)
        self.assertTrue(all(s.issue_type.value=='procedural_rule' for s in p.steps))

    def test_fallback(self):
        for text in ('How do I bake bread?', 'What are the conditions of a contract?',
                     'Does a confession to the police affect proof?', 'What is the punishment for theft?',
                     'Can police seek remand and bail after discovering an admission to a police officer?'):
            a = analyze_query(text)
            self.assertEqual(experimental_plan(a),build_reasoning_plan(a))

    def test_unknown_or_multiple_topics(self):
        a = analyze_query('What happens if a minor signs a contract under pressure and police seek remand and bail?')
        self.assertEqual(experimental_plan(a),build_reasoning_plan(a))

    def test_score_denominators(self):
        self.assertEqual(score({'a','b'},['a','a'],True),dict(recall=.5,precision=.2,hit=1))
        self.assertEqual(score({'a','b'},['a','a']),dict(recall=.5,precision=1,hit=1))
        self.assertEqual(score({'x'},[]),dict(recall=0,precision=0,hit=0))

    def test_control_path(self):
        from src.reasoning.orchestrator import orchestrate
        def search(*args,**kw):
            return []
        query='What is the punishment for theft?'
        original=orchestrate(query,search_fn=search)
        fresh=execute(query,build_reasoning_plan,search,None)
        self.assertEqual(original.status.value,fresh['status'])
        self.assertEqual([d.to_dict() for d in original.state.selected_actions],fresh['decisions'])

    def test_all_fresh_plans(self):
        pairs = [json.loads(l) for l in (HERE/'fresh/pairs.jsonl').read_bytes().splitlines()]
        for b,pair in zip(json.loads(BENCH.read_bytes())['items'],pairs,strict=True):
            a = analyze_query(b['query'])
            for arm,fn in [('control',build_reasoning_plan),('experimental',experimental_plan)]:
                p = fn(a)
                self.assertLessEqual(len(p.steps),MAX_STEPS)
                self.assertEqual(signature(p.to_dict()['steps']),signature(pair[arm]['steps']))
                for s in p.steps:
                    self.assertTrue(requirements_for(s))

    def test_exports(self):
        dest=HERE/'fresh'
        files=compare(dest)
        for name,body in files.items():
            self.assertEqual((dest/name).read_bytes(),body.encode())
        data=json.loads(files['summary.json'])
        self.assertEqual(data['exact']['control']['aligned'],39)
        self.assertEqual(data['compatible']['control']['aligned'],51)
        for mode in ('exact','compatible'):
            self.assertEqual(data[mode]['experimental']['duplicate_objectives'],0)
            self.assertEqual(data[mode]['experimental']['duplicate_queries'],0)
