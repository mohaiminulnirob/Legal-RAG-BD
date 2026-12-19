import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from corrected import *
from static import schedule
class Budget(unittest.TestCase):
    def test_prefix(self):
        for i,a in variants():
            for p in ('control','experimental'):
                c=a[p+'_adaptive']['calls']
                self.assertEqual(c,a[p+'_original']['calls'][:len(c)])
                self.assertLessEqual(max([x['candidate_k'] for x in c]+[0]),40)
    def test_match(self):
        for i,a in data():
            for name,j in schedule(i['query']):
                if j and name.startswith('static'):
                    self.assertEqual((sum(x[1] for x in j),sum(x[2] for x in j)),(15,60))
