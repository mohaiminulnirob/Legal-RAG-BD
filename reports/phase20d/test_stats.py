import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from statistics_dev import *
class Statistics(unittest.TestCase):
    def test_identical(self):
        self.assertEqual(interval({'q':(0,2)},[['q']],10),(0,0,0))
        self.assertEqual(discordance(1,0),1)
    def test_units(self):
        groups=components(json.loads(BENCH.read_bytes())['items'])
        self.assertEqual(len(set(sum(groups,[]))),55)
        self.assertLess(len(groups),55)
