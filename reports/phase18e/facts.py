"""English documentary triggers for conditional application. No fact inferred from a statute."""
import re
# topic, legal condition cue in evidence, affirmative observation, negative observation, request
RULES={
'intent':(r'death|died|homicide|murder|kill',r'intention|knowledge|intends',r'intentional|intended|knew|tried to kill',r'accidental|unintentional|did not intend','What did the actor intend or know about likely harm?'),
'sequence':(r'provocation|fight|defen[cs]e',r'provocation|private defence|assault',r'immediately|first attacked|attacked first',r'after a delay|hours later','Who initiated force and in what sequence did events occur?'),
'threat':(r'defen[cs]e|fight',r'defence|danger|apprehension',r'imminent|immediate danger',r'no danger|threat ended','What threat was present when force was used?'),
'loss':(r'compensation|damages|recover',r'loss|damage',r'lost \d|loss of|suffered loss',r'no loss','What loss resulted from the breach and how?'),
'terms':(r'agreement|contract',r'contract|agreement',r'term requires|agreed to pay|promised to',r'no agreement was made','What obligations did each party agree to?'),
'consent':(r'enforceab|validity',r'consent|coercion',r'freely agreed|voluntarily',r'forced|coerced|under duress','Was consent freely given and under what circumstances?')}
def detect(question,texts,reply=None,attempt=0):
    q=question.lower()
    if not texts:return dict(action='document_gap',facts={},questions=[])
    if not re.search(r'\b(person|party|business|they|we|i|my|someone|report|client|victim)\b',q) or re.search(r'defin|which section|provision|what .*rule|what is |what issues',q):
        return dict(action='information',facts={},questions=[])
    facts={}
    questions=[]
    for k,(topic,law,yes,no,ask) in RULES.items():
        if not re.search(topic,q):continue
        sources=[id for id,t in texts.items() if re.search(law,t,re.I)]
        if not sources:continue
        extra=(reply or {}).get(k,'').strip().lower()
        report=q+' '+extra
        pos,neg=bool(re.search(yes,report)),bool(re.search(no,report))
        state=('contradicted' if pos and neg else 'present' if pos or neg else
               'ambiguous' if extra or re.search('unclear|unknown|unsure|possibly',report) else 'absent')
        facts[k]=dict(state=state,sources=sources)
        if state!='present':questions.append(dict(key=k,question=ask))
    return dict(action=('uncertainty' if attempt else 'clarify') if questions else 'information',facts=facts,questions=questions)

def resume(question,texts,reply):
    first=detect(question,texts)
    keys={q['key'] for q in first['questions']}
    if not keys or not reply or not set(reply)<=keys:raise ValueError('unexpected reply')
    return dict(question=question,evidence=texts,reply=reply,review=detect(question,texts,reply,1))
