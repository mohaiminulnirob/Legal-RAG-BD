import unittest,tempfile,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from batch import *
from pipeline_v1 import spans,decode,check,Invalid,schema
from jsonschema import Draft202012Validator
from unittest.mock import patch

def src(control='completed'):
    return dict(control=control,question='Fixture?',sources={} if control=='ungrounded' else {
        'fixture':dict(text='An example passage with words. '*16,label='Fixture label')})
def example():
    return dict(outcome='answer',information=[dict(text='An illustrative condition applies.',spans=['P1'])],
      explanation=[dict(text='This is conditional.',spans=['P2'])],conditions=[],missing_facts=[],limitation='information_only')
def run_one(x,s=None,finish='stop'):
    return evaluate(json.dumps(x),finish,s or src())
class Generation(unittest.TestCase):
    def test_quote(self):
        result=run_one(example())
        self.assertTrue(result['passed'])
        for k,v in result['rendered']['references'].items():
            self.assertEqual(src()['sources'][v['chunk_id']]['text'][v['start']:v['end']],v['quote'])
    def test_terminal(self):
        for control,d in [('uncertainty_acknowledged','uncertainty'),('no_reasoning_steps','out_of_scope'),('awaiting_clarification','clarify')]:
            x=example()
            self.assertFalse(run_one(x,src(control))['passed'])
            x.update(outcome=d,limitation=d,information=[],missing_facts=['What happened first?'] if d=='clarify' else [])
            self.assertFalse(run_one(x,src(control))['passed'])
            x['explanation']=[]
            self.assertTrue(run_one(x,src(control))['passed'])
    def test_memory(self):
        x=example()
        x['limitation']='unverified'
        self.assertFalse(run_one(x,src('ungrounded'))['passed'])
        for k in ['information','explanation']:x[k][0]['spans']=[]
        self.assertTrue(run_one(x,src('ungrounded'))['passed'])
        self.assertFalse(run_one(x)['passed'])
    def test_no_missing(self):
        for k in example():
            x=example()
            del x[k]
            r=run_one(x)
            self.assertFalse(r['passed'] or r['fields'])
    def test_quotation_injection(self):
        for extra in [{'quotes':{'fixture':'invented'}},{'references':[]},{'citation':'P3'}]:
            self.assertFalse(run_one(dict(example(),**extra))['passed'])
        s=src()
        s['sources']['fixture']['text']='too short'
        self.assertFalse(run_one(example(),s)['passed'])
    def test_ids(self):
        for keys in [[],['NONE'],['P500'],['P1','P1'],['fixture'],[2],None]:
            x=example()
            x['information'][0]['spans']=keys
            self.assertFalse(run_one(x)['passed'])
    def test_invalid_json(self):
        for value in ['{} trailing','{','',None,'{"a":1,"a":2}','{"a":NaN}','[1]',json.dumps(example())[:-1]]:
            self.assertFalse(evaluate(value,'stop',src())['passed'])
    def test_no_partial(self):
        for finish in ['length','content_filter','refusal',None]:
            self.assertFalse(run_one(example(),finish=finish)['passed'])
    def test_fence(self):
        text='\x60'*3+'json\n'+json.dumps(example())+'\n'+'\x60'*3
        x=evaluate(text,'stop',src())
        self.assertTrue(x['passed'] and x['repaired'])
        self.assertFalse(evaluate(text+' trailing','stop',src())['passed'])
    def test_no_prose_refs(self):
        for s in ['Section 302','You must act','\u00a7 2','P3','[Source 1]','You will win','Article 5','']:
            x=example()
            x['explanation'][0]['text']=s
            self.assertFalse(run_one(x)['passed'])
    def test_limit(self):
        for value in ('','uncertainty',None):
            self.assertFalse(run_one(dict(example(),limitation=value))['passed'])
    def test_archived_responses(self):
        report_data=report()
        self.assertEqual(report_data['statuses']['completed'],62)
        self.assertEqual(report_data['first']['pass'],17)
        for row in json.loads((C/'failure_ledger.json').read_bytes()):
            if row['status'] in ('completed','incomplete'):
                rec=json.loads((B/'live'/(row['key']+'.json')).read_bytes())
                if row['status']=='incomplete':
                    with self.assertRaises(Invalid):decode(rec['text'],'length')
                else:self.assertIsInstance(decode(rec['text'],'stop')[0],dict)
    def test_lock(self):
        for stage,n in [('pilot',13),('full',169)]:
            rows=schedule(stage)
            self.assertEqual(len({r['key'] for r in rows}),n)
            for row in rows:
                req=row['request']
                self.assertEqual(req['max_completion_tokens'],2048)
                self.assertEqual(set(json.loads(req['messages'][1]['content'])),{'control','question','spans'})
                self.assertTrue(req['response_format']['json_schema']['strict'])
                Draft202012Validator.check_schema(req['response_format']['json_schema']['schema'])
    def test_unattempted(self):
        with tempfile.TemporaryDirectory() as t:
            r=schedule('pilot')[0]
            self.assertEqual(state(Path(t),r)['status'],'unattempted')
            (Path(t)/(r['key']+'.attempt')).touch()
            self.assertEqual(state(Path(t),r)['status'],'interrupted')
    def test_gates(self):
        self.assertFalse(passed([]))
        with self.assertRaises(ValueError):run('pilot',False,0,0)
        with self.assertRaises(ValueError):run('pilot',True,2,100000)
        with patch('batch.collect',return_value=[]):
            with self.assertRaises(ValueError):gate()
    def test_cost(self):
        with tempfile.TemporaryDirectory() as t:
            with patch('batch.collect',return_value=[dict(id=j['id'],arm=j['arm'],key=j['key'],status='unattempted') for j in schedule('pilot')]):
                snapshot('pilot',Path(t)/'empty')
                self.assertEqual(json.loads((Path(t)/'empty/metrics.json').read_bytes())['cost']['attempts'],0)
