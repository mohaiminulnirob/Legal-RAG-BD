import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from custody import *
class Custody(unittest.TestCase):
    def test_negative(self):
        with self.assertRaises(ValueError):validate([],[],set())
        self.assertEqual(shingles('Same!'),shingles('SAME'))
        self.assertGreater(size(.05,.25),size(.10,.25))
        with self.assertRaises(ValueError):size(.2,.1)
