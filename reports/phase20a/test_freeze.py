import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from freeze import *
class NoRelease(unittest.TestCase):
    def test_pin(self):
        with self.assertRaises(ValueError):verify_a(A/'A.json','0'*64,[])
    def test_blank(self):
        with self.assertRaises(ValueError):release('A','1.0.0',[BASE/'phase17c/export/A_form.csv']*3)
