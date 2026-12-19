import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from replay import *
class Checks(unittest.TestCase):
    def setUp(self):
        self.s=plan('pilot')[0]['src']
        self.i=next(iter(spans(self.s['sources'])))
        p=dict(text='Bananas thrive in tropical climates.',primary=self.i,secondary='NONE')
        self.d=dict(outcome='answer',information=p,explanation=p,condition1='NONE',condition2='NONE',cautions=['facts','scope'])
    def run_case(self,**kw):
        msg=json.dumps(dict(response=dict(self.d,**kw)))
        return examine(self.s,dict(raw=dict(model=MODEL,choices=[dict(finish_reason='stop',message=dict(content=msg))])))
    def test_replay(self):
        self.assertEqual(sum(not r['after_limit_only'] for r in replay()),7)
    def test_limit(self):
        m=dict(self.s,control='ungrounded',sources={})
        self.assertEqual(limit(m,'answer'),'unverified')
        self.assertEqual(limit(m,'uncertainty'),'uncertainty')
        self.assertEqual(limit(self.s,'answer'),'information_only')
    def test_notes(self):
        r=self.run_case()
        for k in self.d['cautions']:self.assertIn(NOTES[k],r['rendered']['limitations'])
    def test_context(self):
        for x in [{},dict(self.s,pending='What?'),dict(self.s,control='ungrounded'),dict(self.s,control='awaiting_clarification')]:
            self.assertRaises(Invalid,route,x)
    def test_terminal(self):
        s=dict(self.s,control='awaiting_clarification',pending='What was signed?')
        self.assertTrue(examine(s,None)['passed'])
        self.assertRaises(Invalid,normalize,s,dict(task(s)['local'],information=[]))
        self.assertFalse(self.run_case(outcome='uncertainty')['passed'])
    def test_ids(self):
        self.assertFalse(self.run_case(information=dict(self.d['information'],primary='FAKE'))['passed'])
    def test_quote(self):
        ref=self.run_case()['rendered']['references'][self.i]
        self.assertEqual(ref['quote'],self.s['sources'][ref['chunk_id']]['text'][ref['start']:ref['end']])
    def test_length(self):
        self.assertFalse(self.run_case(condition3=self.d['information'])['passed'])
    def test_prose(self):
        self.assertEqual(self.run_case(information=dict(self.d['information'],text='Section 999 applies.'))['error'],'prose')
    def test_unsupported(self):
        r=self.run_case()
        self.assertTrue(r['passed'])
        self.assertEqual(r['weak_overlap'],2)
    def test_gate(self):
        self.assertEqual(decision(list(results('pilot'))) if not (HERE/'cache').exists() else decision([dict(error='unattempted')]),'blocked')
        self.assertEqual(decision([dict(passed=True,local=True,action='uncertainty')]*24),'fail')
if __name__=='__main__':unittest.main()
