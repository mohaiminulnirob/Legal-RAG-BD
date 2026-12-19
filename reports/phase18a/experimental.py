"""Opt-in repeated objectives. No benchmark, evidence or evaluation imports."""
from dataclasses import dataclass
import re

from src.reasoning.planner import build_reasoning_plan
from src.reasoning.schemas import IssueType as T, ReasoningPlan, ReasoningStep

MAX_STEPS = 6
CODES = {T.LEGAL_RULE:'relevant_legal_rule', T.PROVISION:'statutory_text',
         T.PROCEDURAL:'procedural_rule'}


@dataclass(frozen=True)
class Objective:
    name: str
    issue: T
    need: str
    terms: str
    parents: tuple = ()


def decomposition(text):
    """Require multiple explicit facets. Do not expand competing topic families."""
    def has(pattern):
        return bool(re.search(r'\b(?:'+pattern+r')\b', text, re.I))

    groups = []
    if has('contracts?|agreements?|contractual'):
        facets = []
        if has('minors?|underage|infant|majority|age|capacity|competent|competence|unsound mind'):
            facets.append(Objective('capacity',T.LEGAL_RULE,'Rule governing the capacity of parties to contract',
                                    'competent to contract age of majority sound mind'))
        if has('consent|coercion|coerced|forced|pressure|duress|undue influence|threats?|fraud|misrepresentation|mistake'):
            facets.append(Objective('assent',T.LEGAL_RULE,'Rule governing defects in free assent to an agreement',
                                    'free consent coercion undue influence fraud misrepresentation mistake'))
        if has('consideration|unlawful object|lawful object|illegal purpose'):
            facets.append(Objective('exchange',T.LEGAL_RULE,'Rule governing permissible consideration and object',
                                    'lawful consideration object agreement forbidden by law'))
        if len(facets)>=2:
            if has('valid|validity|void|enforceable|binding|formation|requirements?|issues?|elements?|conditions?'):
                facets.append(Objective('formation',T.PROVISION,'Statutory conditions for an enforceable agreement',
                                        'agreements are contracts free consent parties competent lawful consideration',
                                        tuple(f.name for f in facets)))
            groups.append(facets)
    if has('confess(?:ion|ions|ed|es|ing)?|admission|statement') and has('police|custody|officer'):
        proof = [Objective('statement',T.PROVISION,'Statutory restrictions on proof of statements to investigators',
                           'confession made to police officer proved against person accused')]
        if has(r'discover\w*|recover\w*|found|locat\w*|led|pointed out|revealed|showed'):
            proof.append(Objective('discovery',T.PROVISION,'Statutory scope of information resulting in discovery',
                                   'information received accused custody fact discovered distinctly proved',
                                   ('statement',)))
        if has('inducement|promise|threat|involuntary'):
            proof.append(Objective('voluntariness',T.PROVISION,'Conditions affecting voluntariness of statements',
                                   'confession inducement threat promise person in authority'))
        if len(proof)>1:
            groups.append(proof)
    custody = []
    if has(r'arrest\w*|apprehend\w*') and has('without (?:a )?warrant|warrantless|grounds? for arrest'):
        custody.append(Objective('arrest',T.PROCEDURAL,'Procedure authorizing arrest without judicial process',
                                 'police officer arrest without warrant magistrate cognizable offence'))
    if has(r'remand|detention|detain\w*|custody|investigation') and has(
            r'remand|hours?|incomplete|finish\w*|complete\w*|extend\w*|time limit|delay\w*'):
        custody.append(Objective('detention',T.PROCEDURAL,'Time limits and authorization for continued detention',
                                 'investigation cannot be completed within twenty four hours forward accused magistrate detention'))
    if has('bail|release on bond'):
        custody.append(Objective('release',T.PROCEDURAL,'Procedure governing release of an arrested person',
                                 'bail bond release arrested person custody'))
    if len(custody)>1:
        groups.append(custody)
    return groups[0] if len(groups)==1 else []


def experimental_plan(analysis):
    base = build_reasoning_plan(analysis)
    if not base.steps or any(s.issue_type not in CODES for s in base.steps):
        return base
    specs = decomposition(analysis.normalized_query)
    unique = {}
    for spec in specs:
        unique.setdefault(spec.name,spec)
    if not 2 <= len(unique) <= MAX_STEPS:
        return base
    ids = {}
    steps = []
    for spec in unique.values():
        sid = f'step_{len(steps)+1}'
        steps.append(ReasoningStep(sid,spec.issue,spec.need,
                      f'{spec.terms}: {analysis.normalized_query}',(CODES[spec.issue],),
                      tuple(ids[p] for p in spec.parents)))
        ids[spec.name] = sid
    return ReasoningPlan(base.query,base.analysis_kind,tuple(steps))
