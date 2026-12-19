import sys,unittest,tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from generate import *
class Batch(unittest.TestCase):
    def test_jobs(self):
        jobs=lines(B/'requests.jsonl')
        self.assertEqual(len({j['id'] for j in jobs}),220)
        for j in jobs:self.assertEqual(set(json.loads(j['request']['input'])),{'question','control','sources'})
    def test_offline(self):
        with tempfile.TemporaryDirectory() as t:self.assertEqual(collect(Path(t)),[])
