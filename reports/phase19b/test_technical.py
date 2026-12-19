import unittest,sys,tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from technical import *
class Status(unittest.TestCase):
    def test_missing(self):
        with tempfile.TemporaryDirectory() as t:
            r,a=inspect(lines(B/'requests.jsonl')[0],Path(t))
            self.assertEqual(r['status'],'unattempted')
            self.assertIsNone(a)
    def test_orders(self):
        from paced import queue
        self.assertEqual(sorted(x['id'] for x in queue()),sorted(x['id'] for x in lines(B/'requests.jsonl')))
