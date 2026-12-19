import sys,unittest,csv
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from candidate import *
class Context(unittest.TestCase):
    def test_links(self):
        keys,plans=context()
        self.assertEqual(len(keys['A']),65)
        self.assertEqual(sum(map(len,plans.values())),64)
        with (BASE/'phase17c/export/A_form.csv').open() as f:
            self.assertEqual(keys['A'],[(r['query_id'],r['expected_id']) for r in csv.DictReader(f)])
