import sys,unittest,tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from figures import *
class Package(unittest.TestCase):
    def test_figures(self):
        with tempfile.TemporaryDirectory() as t:
            render(Path(t))
            files=list(Path(t).glob('*.svg'))
            self.assertGreaterEqual(len(files),10)
            for p in files:
                ElementTree.parse(p)
                self.assertEqual(p.read_bytes(),(E/'tables'/p.name).read_bytes())
