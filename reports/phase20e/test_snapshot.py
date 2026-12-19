import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from verify_snapshot import *
class Snapshot(unittest.TestCase):
    def test_mask(self):
        verify(BASE/'phase19b/snapshot')
