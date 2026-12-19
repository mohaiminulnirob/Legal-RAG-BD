"""Protocol tests use mathematical vectors, blank forms and frozen machine outputs only."""
import csv
from html import unescape
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory
import unittest
from jsonschema import Draft202012Validator

from review import (BENCH, HERE, TRACE, PACK, inputs, fields, categorical, validate_link,
                    mapping_agreement, load, sha, verify_manifest)
from workflow import pinned, write
from rescore import evaluate


class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.context = inputs()
        cls.rows = json.loads(TRACE.read_bytes())['per_query']
        # The original machine alignment is a control, never a human submission.
        cls.control = []
        for r in cls.rows:
            for s in r['per_step_evidence']:
                cls.control.append(dict(query_id=r['query_id'],expected_id=s['benchmark_step_id'],
                                        system_id=s['system_step_id'] or ''))
            if not r['per_step_evidence']:
                cls.control.append(dict(query_id=r['query_id'],expected_id='scope',system_id=''))

    def test_protected(self):
        verify_manifest(HERE.parent/'phase17a/baseline.sha256')

    def test_forms(self):
        for stage in ('A','B'):
            with (PACK/f'{stage}_form.csv').open(encoding='utf8') as f:
                rows = list(csv.DictReader(f))
            self.assertEqual([(r['query_id'],r.get('expected_id','')) for r in rows],self.context[0][stage])
            self.assertTrue(all(not any(v for k,v in r.items() if k not in ('query_id','expected_id')) for r in rows))

    def test_blank_not_importable(self):
        for stage in ('A','B'):
            with self.assertRaisesRegex(ValueError,'missing'):
                load(stage,PACK/f'{stage}_form.csv',self.context)

    def test_wrong_header_and_incomplete(self):
        with self.assertRaisesRegex(ValueError,'header'):
            load('A',PACK/'B_form.csv',self.context)
        with TemporaryDirectory() as tmp:
            path = Path(tmp)/'empty.csv'
            path.write_text(','.join(fields('B'))+'\n',encoding='utf-8-sig')
            with self.assertRaisesRegex(ValueError,'coverage'):
                load('B',path,self.context)

    def test_html(self):
        a,b = [(PACK/name).read_text(encoding='utf8') for name in ('A_objectives.html','B_evidence.html')]
        for item in json.loads(BENCH.read_bytes())['items']:
            for page in (a,b):
                self.assertEqual(page.count('<article id="'+item['query_id']+'">'),1)
                self.assertIn(item['query'],unescape(page))
        self.assertEqual(a.count('<details>'),55)
        self.assertEqual(a.count('<p>E '),62)
        self.assertEqual(a.count('<p>S '),60)
        self.assertEqual(b.count('<h3>Adaptive call '),74)
        self.assertEqual(b.count('<h3>Baseline ranking'),55)
        self.assertEqual(b.count('<h3>Final adaptive union'),55)
        self.assertEqual(b.count('<article '),329)
        for page in (a,b):
            self.assertNotRegex(page,r'<(?:script|iframe|form)\b')
            self.assertTrue(set(re.findall('href="#([^"]+)"',page)) <= set(re.findall('id="([^"]+)"',page)))
        self.assertNotIn('act_act-print-',a)

    def test_kappa(self):
        result = categorical([('x','x'),('x','y'),('y','y'),('y','y')])
        self.assertEqual((result['observed'],result['chance'],result['kappa']),(.75,.5,.5))
        self.assertEqual(categorical([('1','2'),('2','1')])['kappa'],-1)

    def test_local_link_constraints(self):
        used = set()
        plans = {'x':{'s'},'y':{'s'}}
        validate_link(('x','a'),'s','equivalent',plans,used)
        validate_link(('y','a'),'s','equivalent',plans,used)
        for sid,rel in [('s','equivalent'),('z','equivalent'),('','equivalent'),
                        ('s','partial'),('','scope_out'),('','unknown')]:
            with self.assertRaises(ValueError):
                validate_link(('x','b'),sid,rel,plans,used)
        with self.assertRaises(ValueError):
            validate_link(('x','scope'),'','missing',plans,used)

    def test_empty_and_constant(self):
        for pairs in ([],[('x','x')]):
            self.assertIsNone(categorical(pairs)['kappa'])
        self.assertIsNone(mapping_agreement([('','')])['link_f1'])

    def test_identity_vs_link_presence(self):
        m = mapping_agreement([('x','x'),('x','y'),('',''),('x','')])
        self.assertEqual((m['exact'],m['jaccard'],m['link_f1']),(.5,.25,.4))
        self.assertEqual(m['linked']['observed'],.75)

    def test_release_schema(self):
        schema = json.loads((HERE/'mapping.schema.json').read_bytes())
        Draft202012Validator.check_schema(schema)
        self.assertFalse(Draft202012Validator(schema).is_valid({'mapping':self.control}))

    def test_no_replacement_or_bad_pin(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp)/'empty.json'
            path.write_bytes(b'{}')
            with self.assertRaises(FileExistsError):
                write(path,{})
            with self.assertRaisesRegex(ValueError,'pin mismatch'):
                pinned(path,sha(b'124'),self.context)

    def test_original_machine_control(self):
        metrics = evaluate(self.rows,self.control)
        self.assertEqual(metrics['aligned'],39)
        self.assertAlmostEqual(metrics['evidence']['recall'],0.43010752688172044)
        self.assertAlmostEqual(metrics['evidence']['precision'],0.08655913978494624)
        self.assertAlmostEqual(metrics['accuracy'],26/55)
        self.assertAlmostEqual(metrics['comparable_accuracy'],26/49)
        self.assertEqual((metrics['gains'],metrics['losses']),(0,0))

    def test_duplicate_and_reused(self):
        with self.assertRaisesRegex(ValueError,'duplicate'):
            evaluate(self.rows,self.control+self.control[:1])
        bad = [dict(r) for r in self.control]
        pair = [r for r in bad if r['query_id']=='q038']
        pair[1]['system_id'] = pair[0]['system_id']
        with self.assertRaises(ValueError):
            evaluate(self.rows,bad)
