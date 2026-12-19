import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from answers import *
class Answers(unittest.TestCase):
    def test_guard(self):
        src={'D':dict(text='Some evidence excerpt',label='L')}
        x=dict(information='Conditional',conditions='',explanation='',limitations='Uncertain',missing_facts='',citations=['D'],quotes={'D':'Some evidence'})
        self.assertEqual(validate(json.dumps(x),src,'completed')['references'],['L'])
        for wrong in [dict(information='Section 88'),dict(citations=['X']),dict(quotes={'D':'fabricated text'}),dict(citations=[],quotes={})]:
            with self.assertRaises(ValueError):validate(json.dumps(dict(x,**wrong)),src,'completed')
