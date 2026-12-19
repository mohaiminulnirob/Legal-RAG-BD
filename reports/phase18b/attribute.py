"""Sequential query-local evidence allocation. No evaluation or benchmark imports."""
from dataclasses import dataclass
import re

from src.reasoning.evidence_rules import match_requirement, requirements_for
from src.reasoning.schemas import ReasoningStep

STOP = set("""what which when where that have would could should how does person another
under after before then might about some relevant retrieve identify potentially legal issue
provision provisions rule rules statutory scope text referenced evidence step query relation
question conditions applicable apply elements describing requirement requirements
with from into their against were they this there must shall without involving someone
whether following only these those other given""".split())


def tokens(text):
    return {x for x in re.findall('[a-z]{4,}',text.casefold()) if x not in STOP}


@dataclass(frozen=True)
class Source:
    call: int
    step: str
    rank: int
    query: str


def relevance(step, doc):
    prefix, _, question = step.retrieval_query.partition(': ')
    words = tokens((doc.get('section_title') or '')+' '+(doc.get('section_content') or ''))
    focus = words & tokens(step.objective+' '+prefix)
    context = words & tokens(question)
    matches = [req for req in requirements_for(step)
               if match_requirement(req,step,(doc,)).matched_evidence_ids]
    return dict(score=2*len(focus)+len(context-focus)+2*bool(matches),
                focus=sorted(focus),context=sorted(context),matches=matches)


class Store:
    """One instance per question. Feed one ordered batch at a time."""
    def __init__(self):
        self.docs = {}
        self.sources = {}
        self.native = {}
        self.call = 0

    def observe(self, step: ReasoningStep, records, enabled=True):
        self.call += 1
        sid = step.step_id
        own = self.native.setdefault(sid,{})
        for rank,doc in enumerate(records,1):
            k = doc['chunk_id']
            if not k or (k in self.docs and self.docs[k]!=doc):
                raise ValueError('invalid or conflicting chunk')
            self.docs.setdefault(k,doc)
            self.sources.setdefault(k,[]).append(Source(self.call,sid,rank,step.retrieval_query))
            own.setdefault(k,None)
        if len(own)>100:
            raise ValueError('exceeds original attachment cap')
        ids = list(own)
        event = dict(call=self.call,target=sid,native=ids,allocated=ids.copy(),
                     candidates=[],incoming=None,displaced=None)
        if not enabled or len(ids)<=2 or len(self.docs)==len(ids):
            return event
        # Keep first two. For a tie, displace the later native position.
        weak, position = min((relevance(step,self.docs[ids[i]])['score'],-i)
                             for i in range(2,len(ids)))
        event.update(weak_score=weak,weak_id=ids[-position])
        eligible = []
        for k,doc in self.docs.items():
            if k in own:
                continue
            origins = [o for o in self.sources[k] if o.step!=sid and o.call<self.call]
            if not origins:
                continue
            source = min(origins,key=lambda o:(o.rank,o.call))
            info = relevance(step,doc)
            if source.rank>5:
                reason = 'source_depth'
            elif not info['matches']:
                reason = 'no_positive_requirement'
            elif not info['context'] or len(set(info['context']+info['focus']))<2:
                reason = 'weak_context'
            elif info['score']<weak+2:
                reason = 'insufficient_margin'
            else:
                reason = 'eligible'
                eligible.append((-info['score'],source.rank,source.call,k))
            event['candidates'].append(dict(chunk_id=k,source=vars(source),reason=reason,**info))
        if eligible:
            chosen = min(eligible)[-1]
            event.update(incoming=chosen,displaced=ids[-position])
            event['allocated'][-position] = chosen
        return event
