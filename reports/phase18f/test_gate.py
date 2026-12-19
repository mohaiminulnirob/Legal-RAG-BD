import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from gate import *
class Policy(unittest.TestCase):
    def test_bound(self):
        i,a=next(data())
        r=a['control_original']
        self.assertEqual(gate(r,['term'])['status'],'awaiting_clarification')
        self.assertEqual(gate(r,['term'],1)['status'],'uncertainty_acknowledged')
    def test_dependency(self):
        r=next(data())[1]['control_original']
        r['steps'][0]['depends_on']=['missing']
        self.assertEqual(gate(r)['status'],'uncertainty_acknowledged')
