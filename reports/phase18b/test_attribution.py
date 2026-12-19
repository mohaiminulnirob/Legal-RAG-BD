"""Offline tests of chronology, provenance, slot controls and frozen results."""
import csv
from io import StringIO
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
from replay import HERE, allocation_inputs, results, project, replay, apply
from attribute import Store
from src.reasoning.schemas import ReasoningStep, IssueType


def step(name='recipient',query='search text: orchard tenancy rent'):
    return ReasoningStep(name,IssueType.PROVISION,'orchard tenancy',query,('statutory_text',))


def doc(name,content='unrelated'):
    return dict(chunk_id=name,section_id='Z',section_content=content)


class Allocator(unittest.TestCase):
    def setUp(self):
        self.store = Store()
        self.native = [doc('one'),doc('two'),doc('three'),doc('four')]
        self.good = doc('share','orchard tenancy rent')
        self.sender = step('sender')
        self.recipient = step()

    def test_dedup_preserves_all_occurrences(self):
        self.store.observe(self.sender,[self.good,self.good])
        self.store.observe(self.sender,[self.good])
        self.assertEqual(len(self.store.docs),1)
        self.assertEqual([(o.call,o.rank) for o in self.store.sources['share']],[(1,1),(1,2),(2,1)])
        with self.assertRaisesRegex(ValueError,'conflicting'):
            self.store.observe(self.sender,[doc('share')])

    def test_chronology_and_protected_ranks(self):
        self.store.observe(self.sender,[self.good,doc('alt','orchard tenancy rent')])
        e=self.store.observe(self.recipient,self.native)
        self.assertEqual(e['allocated'],['one','two','three','share'])
        self.assertEqual(e['native'],['one','two','three','four'])
        self.assertEqual(e['candidates'][0]['source']['call'],1)
        self.assertEqual(set(self.store.sources),set(self.store.docs))
        self.assertEqual(self.store.sources['share'][0].step,'sender')
        self.assertEqual(len(self.store.sources['share']),1)

    def test_no_future_or_cross_query(self):
        event=self.store.observe(self.recipient,self.native)
        self.store.observe(self.sender,[self.good])
        self.assertEqual(event['allocated'],event['native'])
        self.assertEqual(event['candidates'],[])
        self.assertIsNone(Store().observe(self.recipient,self.native)['incoming'])

    def test_retries_keep_native_history(self):
        self.store.observe(self.sender,[self.good])
        self.store.observe(self.recipient,self.native)
        again=self.store.observe(self.recipient,self.native+[self.good])
        self.assertIsNone(again['incoming'])
        self.assertEqual(again['allocated'],['one','two','three','four','share'])

    def test_reject_low_rank_or_no_context(self):
        self.store.observe(self.sender,[doc(str(k)) for k in range(5)]+[self.good])
        e=self.store.observe(self.recipient,self.native)
        self.assertIsNone(e['incoming'])
        self.assertEqual(e['candidates'][-1]['reason'],'source_depth')
        self.assertEqual(e['candidates'][0]['reason'],'weak_context')

    def test_no_ambiguous_requirement(self):
        self.store.observe(self.sender,[doc('share','orchard tenancy rent shall')])
        target=ReasoningStep('target',IssueType.LEGAL_RULE,'orchard tenancy','rule: orchard tenancy rent',
                             ('relevant_legal_rule',))
        e=self.store.observe(target,self.native)
        self.assertIsNone(e['incoming'])
        self.assertEqual(e['candidates'][0]['reason'],'no_positive_requirement')

    def test_margin_and_slots(self):
        self.store.observe(self.sender,[self.good])
        self.assertIsNone(self.store.observe(self.recipient,self.native[:2])['incoming'])
        e=self.store.observe(self.recipient,[doc('last','orchard tenancy rent')])
        self.assertIsNone(e['incoming'])
        self.assertEqual(e['candidates'][0]['reason'],'insufficient_margin')

    def test_disabled_path(self):
        self.store.observe(self.sender,[self.good])
        e=self.store.observe(self.recipient,self.native,False)
        self.assertEqual(e['native'],e['allocated'])


class FrozenReplay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pairs,cls.docs=allocation_inputs()
        cls.files=results(cls.pairs,cls.docs)
        cls.summary=json.loads(cls.files['summary.json'])

    def test_exports(self):
        for name,value in self.files.items():
            self.assertEqual((HERE/'results'/name).read_bytes(),value.encode())

    def test_anchor_and_ceilings(self):
        for arm,hits,transfers in [('control',28,4),('experimental',34,3)]:
            for mode,extra in [('exact',0),('compatible',11)]:
                item=self.summary[arm][mode]
                a,b=item['native'],item['reuse']
                self.assertEqual(a['own_hits'],hits+extra)
                self.assertEqual(b['reused'],transfers)
                self.assertEqual(b['own_hits'],b['diagnostics']['prefix']['hits'])
                self.assertEqual(item['changes']['lost_hits'],0)
                for k in ('slots','returned','calls','unique','candidates','confusion','raw_correct'):
                    self.assertEqual(a[k],b[k])

    def test_every_prefix_independent_of_future(self):
        for p in self.pairs:
            for a in ('control','experimental'):
                r=p[a]
                steps=list(map(project,r['steps']))
                _,events=replay(steps,r['calls'],self.docs,True)
                for n,e in enumerate(events,1):
                    earlier=r['calls'][:n]
                    allowed={x:self.docs[x] for c in earlier for x in c['chunk_ids']}
                    _,again=replay(steps,earlier,allowed,True)
                    self.assertEqual(again,events[:n])
                    self.assertEqual(len(e['allocated']),len(set(e['allocated'])))
                    self.assertTrue(set(e['allocated'])<=allowed.keys())
                    for c in e['candidates']:
                        self.assertLess(c['source']['call'],n)
                        self.assertNotEqual(c['source']['step'],e['target'])
                if p['query_id']=='q043' and a=='experimental':
                    self.assertEqual([len(s['evidence']) for s in apply(r,events)['steps']],[15,0,0])

    def test_prior_misses(self):
        cases=list(csv.DictReader(StringIO(self.files['prior20.csv'])))
        self.assertEqual(len(cases),20)
        self.assertEqual(sum(x['control_reason']=='no matched target' for x in cases),19)
        self.assertEqual(sum(x['experimental_reason']=='native hit' for x in cases),4)

    def test_provenance_reconstructs_rankings(self):
        lp=list(map(json.loads,self.files['ledger.jsonl'].splitlines()))
        self.assertEqual(len(lp),110)
        for ledger in lp:
            r=next(p[ledger['planner']] for p in self.pairs if p['query_id']==ledger['query_id'])
            seen={}
            for k,origins in ledger['provenance'].items():
                for o in origins:
                    self.assertEqual(r['calls'][o['call']-1]['query'],o['query'])
                    seen[o['call'],o['rank']]=k
            self.assertEqual(seen,{(i,j):k for i,c in enumerate(r['calls'],1) for j,k in enumerate(c['chunk_ids'],1)})
