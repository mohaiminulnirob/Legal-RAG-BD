import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from system import *
class System(unittest.TestCase):
    def test_configurations(self):
        for name in ['candidate','original','conventional']:
            calls=[]
            def search(q,**kw):
                calls.append(q)
                return []
            r=execute('What is murder?',name,search,object())
            self.assertTrue(0<len(calls)<=3)
            if name!='conventional':self.assertNotEqual(r.status.value,'completed')
    def test_replay(self):
        from fixed import read_docs
        from src.retrieval.bm25 import retrieval_text
        cases=list(data())
        docs=read_docs({k for i,a in cases for p in ('control_original','experimental_original') for c in a[p]['calls'] for k in c['chunk_ids']})
        for i,a in cases:
            for system,p in [('original','control_original'),('candidate','experimental_original')]:
                run=a[p]
                calls=iter(zip(run['calls'],run['provenance']))
                def search(query,**kw):
                    c,src=next(calls)
                    self.assertEqual((query,kw['top_k'],kw['candidate_k']),(c['query'],c['top_k'],c['candidate_k']))
                    result=[]
                    for k in c['chunk_ids']:
                        d=docs[k].copy()
                        rank=next(x for x in src['records'] if x['chunk_id']==k)
                        if not rank['bm25_rank']:
                            d['section_content']=retrieval_text(d)
                            d.pop('section_title',None)
                        d.update({k:v for k,v in rank.items() if v is not None})
                        result.append(d)
                    return result
                r=execute(i['query'],system,search,object())
                self.assertEqual(r.status.value,run['status'])
                self.assertEqual([x.to_dict() for x in r.state.selected_actions],run['decisions'])
                self.assertIsNone(next(calls,None))
