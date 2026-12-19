"""Run via unittest discovery in reports/phase17c."""
import csv
from io import StringIO
import re
import unittest

from alignment import Step, align
from evaluate import HERE, conditioned, evaluate, project, read, score, source_objectives


class ReviewTests(unittest.TestCase):
    def setUp(self):
        self.general = Step('e','legal_rule','Retrieve the legal rule relevant to the query')
        self.offence = Step('p','offence','Identify potentially relevant offence provisions and their elements')

    def test_occurrence_and_one_use(self):
        a, b = Step('a','offence',''), Step('b','offence','')
        for m in ['exact','compatible','text']:
            self.assertEqual(align(m, '', [a,b],[self.offence]), {'a':('p','exact occurrence')})

    def test_exact_priority(self):
        specific = Step('s','offence','')
        got = align('compatible','',[self.general,specific],[self.offence])
        self.assertEqual(set(got), {'s'})

    def test_no_tie_break(self):
        other = Step('e2','legal_rule','')
        self.assertFalse(align('compatible','',[self.general,other],[self.offence]))
        self.assertFalse(align('compatible','',[self.general],[self.offence,Step('p2','statutory_provision','')]))
        with self.assertRaises(ValueError):
            align('exact','',[self.general,self.general],[])

    def test_text_requires_explicit_task(self):
        args = ([self.general],[self.offence])
        self.assertTrue(align('compatible','Who is liable?',*args))
        self.assertFalse(align('text','Who is liable?',*args))
        self.assertTrue(align('text','What offence applies?',*args))
        self.assertFalse(align('text','Which provision applies?',*args))

    def test_no_evidence_leakage(self):
        items, trace = read()
        templates = source_objectives()
        for b,r in zip(items, trace['per_query'], strict=True):
            before = project(b,r,templates)
            for s in b['expected_reasoning_steps']:
                s['relevant_evidence'] = ['sentinel']
            b['expected_outcome'] = 'sentinel'
            for k in set(r)-{'planned_steps'}:
                r[k] = 'sentinel'
            self.assertEqual(before,project(b,r,templates))

    def test_metrics(self):
        self.assertEqual(score(['a','b'],['a','a','c']),(.5,.5,1))
        self.assertEqual(score(['x'],[]),(0,0,0))
        self.assertEqual(conditioned('answer',[]),'answer')
        self.assertEqual(conditioned('answer',[1,0]),'uncertainty')
        self.assertEqual(conditioned('clarify',[0]),'clarify')
        self.assertEqual(conditioned('uncertainty',[1]),'uncertainty')

    def test_frozen_comparison(self):
        output = evaluate(*read())
        metrics = list(csv.DictReader(StringIO(output['metrics.csv'])))
        self.assertEqual([(x['aligned'],x['hits'],x['correct']) for x in metrics],
                         [('39','28','26'),('51','39','35'),('45','34','32'),('','48','40')])
        rows = list(csv.DictReader(StringIO(output['steps.csv'])))
        misses = [x for x in rows if not x['exact_id']]
        self.assertEqual(len(misses),23)
        self.assertEqual(sum(int(x['pool_hit']) for x in misses),19)
        self.assertEqual(sum(x['exact_hit']=='0' and x['pool_hit']=='1' for x in rows),20)

    def test_review_boundaries(self):
        a = (HERE/'export/A_objectives.html').read_text(encoding='utf8')
        self.assertEqual(a.count('<article '),55)
        for forbidden in ['act_act-print-', 'baseline', 'adaptive_outcome', 'unmatched', 'gold_hit']:
            self.assertNotIn(forbidden,a)
        b = (HERE/'export/B_evidence.html').read_text(encoding='utf8')
        links = set(re.findall('href="#([^"]+)"',b))
        self.assertTrue(links <= set(re.findall('id="([^"]+)"',b)))
        self.assertEqual(len([k for k in links if k.startswith('act_')]),274)
        self.assertEqual(b.count('<b>original</b>'),2)
        for stage,n in [('A',65),('B',55)]:
            with (HERE/f'export/{stage}_form.csv').open(encoding='utf8') as f:
                self.assertEqual(len(list(csv.DictReader(f))),n)
