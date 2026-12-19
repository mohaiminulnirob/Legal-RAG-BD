import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from target import *
from test_checker import task,record
from score import data,lines

class Target(unittest.TestCase):
    def test_generic(self):
        for body in ['Capacity shall be examined.','A contract may be written.','capacity contract']:
            s=task(record(body),objective='capacity')
            self.assertEqual(target(s),assess_step(s))
    def test_positive(self):
        s=task(record('Every competent person may contract.'),objective='capacity')
        self.assertEqual(target(s).status,S.SUPPORTED)
    def test_preserved(self):
        for x in lines(BASE/'phase18c1/live/fixed.jsonl'):
            self.assertEqual(x['recorded'],x['reconstructed'])
            if x['requirements']!=['relevant_legal_rule']:
                self.assertEqual(x['recorded'],x['alternative'])
    def test_pairs(self):
        self.assertEqual(len(list(data())),55)
