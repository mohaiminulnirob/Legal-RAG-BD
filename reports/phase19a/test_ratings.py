import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from ratings import *
class Pending(unittest.TestCase):
    def test_no_judgment(self):
        self.assertIsNone(agreement([])['linear_kappa'])
    def test_empty_form(self):
        f=Path(__file__).resolve().parents[1]/'phase19b/form.csv'
        with self.assertRaises(ValueError):form(f,f,{})
