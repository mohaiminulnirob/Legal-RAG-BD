import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from coordinate import *
class Coordinator(unittest.TestCase):
    def test_masks(self):
        qs=json.loads((HERE/'questions.json').read_bytes())
        self.assertEqual(len(qs),55)
        self.assertTrue(all(type(v)==str for v in qs.values()))
        self.assertEqual(sum(bool(x) for x in prompts().values()),7)
    def test_blank(self):
        for stage in ('facts','targeting'):
            path=HERE/(stage+'.csv')
            with path.open() as f:
                rows=list(csv.DictReader(f))
            self.assertEqual([r['query_id'] for r in rows],list(questions()))
            self.assertTrue(all(v=='' for r in rows for k,v in r.items() if k!='query_id'))
            with self.assertRaises(ValueError):read(stage,path)
    def test_closed(self):
        empty=json.loads((HERE/'approval-template.json').read_bytes())
        with self.assertRaises(ValueError):readiness(empty,empty)
        fixture={k:hashlib.sha256(('test-only-'+k).encode()).hexdigest() for k in KEYS}
        with self.assertRaises(ValueError):readiness(fixture,dict(fixture,code=fixture['index']))
        with self.assertRaises(ValueError):readiness(fixture,{})
