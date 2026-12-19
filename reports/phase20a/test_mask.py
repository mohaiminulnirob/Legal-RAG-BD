import json,unittest
from pathlib import Path
class Mask(unittest.TestCase):
    def test_mask(self):
        a=json.loads(Path(__file__).with_name('A.json').read_bytes())
        self.assertEqual(len(a),55)
        self.assertEqual(sum(len(i['expected']) for i in a),62)
        for word in ['chunk_id','rank','score','expected_outcome','evidence','assessment']:
            self.assertNotIn('"'+word+'"',json.dumps(a))
