import sys
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE/'phase18c1'))
from score import *
"""Post-decision concept overlap and scripted state transitions only."""
from facts import resume
from fixed import read_docs
import re
# Post hoc coarse concept crosswalk. Never imported by detector.
concepts=dict(intent='inten|know',sequence='sequence|initiated',threat='threat',loss='loss',terms='terms',consent='consent')
answers=dict(intent='The person knew',sequence='immediately',threat='imminent',loss='loss of money',terms='agreed to pay',consent='voluntarily')
def audit():
    rows=[]
    cases=list(data())
    docs=read_docs({k for i,a in cases for c in a['control_original']['calls'] for k in c['chunk_ids']})
    for (i,a),fact in zip(cases,lines(BASE/'phase18e/facts.jsonl'),strict=True):
        keys=[q['key'] for q in fact['questions']]
        if not keys:continue
        evidence={k:docs[k]['section_content'] for c in a['control_original']['calls'] for k in c['chunk_ids']}
        matched=[k for k in keys if any(re.search(concepts[k],g,re.I) for g in fact['expected'])]
        replies={k:answers[k] for k in keys}
        result=resume(i['query'],evidence,replies)
        unknown=resume(i['query'],evidence,dict.fromkeys(keys,'unknown'))
        check(result['question']==i['query'] and result['evidence']==evidence,'context')
        rows.append(dict(query=i['query_id'],requested=keys,expected=fact['expected'],proxy=matched,script=json.dumps(replies),
            answered=result['review']['action'],unresolved=unknown['review']['action']))
    print(len(rows),sum(len(r['proxy']) for r in rows),sum(len(r['requested']) for r in rows),sum(len(r['expected']) for r in rows))
    save(BASE/'phase18e/scripted.csv',csv_text(rows))
if __name__=='__main__':audit()
