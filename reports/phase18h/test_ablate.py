import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from ablate import *
class Ablate(unittest.TestCase):
    def test_reproduce(self):
        run()
    def test_dependency(self):
        for row in lines(H/'paths.jsonl'):
            for key in ['static14','static18','no_adaptation']:
                arm=row['arms'][key]
                done=set()
                for d,s in zip(arm['decisions'],arm['steps'],strict=True):
                    if d['action']=='continue':
                        self.assertTrue(set(s['depends_on'])<=done)
                        done.add(s['step_id'])
