import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import independent
class Reanalysis(unittest.TestCase):
    def test_double_entry(self):
        self.assertEqual(len(independent.check('experimental_original')),55)
        self.assertEqual(len(independent.check('control_original')),55)
