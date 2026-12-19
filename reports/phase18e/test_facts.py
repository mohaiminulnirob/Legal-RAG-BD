import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from facts import *
class Facts(unittest.TestCase):
    q='A person caused death. What applies?'
    t={'source':'intention or knowledge'}
    def test_resume(self):
        self.assertEqual(detect(self.q,self.t)['action'],'clarify')
        self.assertEqual(resume(self.q,self.t,{'intent':'knew'})['review']['action'],'information')
        self.assertEqual(resume(self.q,self.t,{'intent':'unknown'})['review']['action'],'uncertainty')
    def test_negative(self):
        self.assertEqual(detect('What is homicide?',self.t)['questions'],[])
        self.assertEqual(detect(self.q,{'a':'fees'})['questions'],[])
        self.assertEqual(detect(self.q+' He knew.',self.t)['questions'],[])
    def test_conflict(self):
        self.assertEqual(detect(self.q+' He knew but it was accidental.',self.t)['facts']['intent']['state'],'contradicted')
