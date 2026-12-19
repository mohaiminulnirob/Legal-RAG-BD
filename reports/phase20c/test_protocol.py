import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from protocol import *
class Gate(unittest.TestCase):
    def test_closed(self):
        with self.assertRaises(ValueError):gate({},{})
        with self.assertRaises(ValueError):gate(dict.fromkeys(KEYS,'0'*64),{})
