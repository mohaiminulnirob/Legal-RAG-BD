"""Opt-in documentary sufficiency only. No benchmark, retrieval or policy imports."""
import re
from collections import defaultdict

from src.reasoning.evidence_rules import match_requirement, requirements_for, _NAMED_OFFENCE
from src.reasoning.sufficiency import (EvidenceAssessment, ReasonCode as R,
                                      SufficiencyStatus as S, _validate_evidence)

STOP = set("""what when where which with from case does section act under provision legal
rule applicable apply applies relevant evidence elements another person someone
would could should offences offence about that this into been were against
after before their there they during without article question define definition
penalty punishment punishable punishment law code statutory what may shall
must required requirement requirements provisions rules""".split())
# Each profile maps generated-objective cues to two facets required in one provision.
PROFILES = [
    ('capacity', r'capacity|competenc', r'competent|capacity|incapable', r'contract|agreement'),
    ('assent', r'assent|free consent', r'consent', r'coercion|undue influence|fraud|mistake|misrepresentation|free'),
    ('exchange', r'consideration', r'consideration|object', r'unlawful|lawful|forbidden'),
    ('formation', r'enforceable agreement', r'agreement', r'contract|enforceable'),
    ('disclosure', r'discovery', r'discover', r'information|statement'),
    ('statement', r'proof of statements', r'confession|statement', r'police|officer|custody'),
    ('voluntariness', r'voluntariness', r'confession|statement', r'threat|inducement|promise'),
    ('arrest', r'authorizing arrest', r'arrest', r'warrant|magistrate'),
    ('detention', r'continued detention', r'deten|custody', r'hours?|magistrate|days?'),
    ('release', r'release of an arrested', r'bail|bond', r'release|custody|arrest'),
]
OPERATIVE = re.compile(r'\b(shall|may|must|means|includes?|whoever|every|entitled|cannot|'
                       r'is|are|deemed|unless|provided|constitutes?|commits?|liable|defined)\b',re.I)
PENALTY = re.compile(r'\b(?:shall be punished|punishable|liable to imprisonment)\b',re.I)


def words(text):
    return {w for w in re.findall('[a-z]{4,}',text.casefold()) if w not in STOP}


def evidence_rule(step):
    return next((p for p in PROFILES if re.search(p[1],step.objective,re.I)),None)


def assess(step):
    records, malformed, conflict = _validate_evidence(step)
    unknown = False
    try:
        reqs = requirements_for(step)
    except ValueError:
        reqs = tuple(step.required_evidence_types)
        unknown = True
    _,sep,question = step.retrieval_query.partition(': ')
    if not sep:
        question = step.retrieval_query
    section = re.search(r'\b(?:section|article)\s+(\d+[a-z]?)\b',question,re.I)
    topic = words(question)
    profile = evidence_rule(step)
    by_ref = defaultdict(set)
    for doc in records:
        ref = (doc['source_file'] if doc.get('source_file') else doc['source_url'],str(doc['section_id']))
        by_ref[ref].add(' '.join(doc['section_content'].casefold().split()))
    conflict |= any(len(versions)>1 for versions in by_ref.values())
    accepted, partial, doubtful = defaultdict(list),set(),set()
    reasons,signals = [],[]
    reasons.append(R.HAS_EVIDENCE if records else R.NO_EVIDENCE)
    if malformed:
        reasons.append(R.MALFORMED_EVIDENCE)
    if conflict:
        reasons.append(R.CONFLICTING_EVIDENCE_RECORDS)
    if unknown:
        reasons.append(R.UNKNOWN_REQUIREMENT)
    signals.append('documentary_profile:'+(profile[0] if profile else step.issue_type.value))
    # No factual findings can be inferred solely from the existence of legislation.
    signals.append('factual_sufficiency:unassessed')
    for doc in records:
        key = doc['chunk_id']
        body = doc['section_content']
        if doc.get('is_repealed') is True:
            doubtful.add(key)
            signals.append('version_review:'+key)
            continue
        ref_match = bool(section and re.fullmatch(re.escape(section[1])+r'(?:\s*\(.*\))?',str(doc['section_id']).strip(),re.I))
        shared = topic & words(body)
        topical = len(shared)>=min(2,max(1,len(topic)))
        normative = bool(OPERATIVE.search(body))
        if profile:
            facets = [bool(re.search(p,body,re.I)) for p in profile[2:]]
            topical = all(facets)
            if any(facets) and not topical:
                partial.add(key)
        if section and not ref_match:
            if topical:
                partial.add(key)
            continue
        # A precise reference without descriptive terms can support a text lookup.
        if ref_match and (not topic or shared):
            topical = True
        for req in (() if unknown else reqs):
            match = match_requirement(req,step,(doc,))
            type_ok = bool(match.matched_evidence_ids)
            if req in {'relevant_legal_rule','statutory_text'}:
                type_ok = normative
            elif req=='procedural_rule':
                type_ok = normative and (type_ok or bool(profile) or bool(re.search(
                    r'\b(arrest|warrant|investigation|detention|magistrate|custody|remand)\b',body,re.I)))
            elif req=='punishment_provision':
                type_ok = type_ok or (bool(PENALTY.search(body)) and (ref_match or
                    (topical and len(shared)>=2 and not _NAMED_OFFENCE.search(question))))
            elif req=='exception_or_defence_provision':
                type_ok = type_ok and normative
            if topical and type_ok:
                accepted[req].append(key)
                signals.append(f'match:{req}:{key}:terms={",".join(sorted(shared))}:reference={int(ref_match)}')
            elif topical and match.ambiguous_evidence_ids:
                doubtful.add(key)
            elif topical or (shared and type_ok and not profile) or ref_match:
                partial.add(key)
    missing = tuple(req for req in reqs if not accepted[req])
    relevant = {k for group in accepted.values() for k in group}
    if relevant:
        reasons.append(R.REQUIRED_TYPE_MATCH)
    if missing:
        reasons.append(R.MISSING_REQUIRED_EVIDENCE)
        signals.extend('unmet:'+req for req in missing)
    if doubtful:
        signals.extend('ambiguous:'+k for k in sorted(doubtful))
    signals.extend('partial:'+k for k in sorted(partial-relevant-doubtful))
    if malformed or conflict or unknown or not records:
        status = S.UNCERTAIN
    elif not missing:
        status = S.SUPPORTED
    elif doubtful:
        status = S.UNCERTAIN
        reasons.append(R.AMBIGUOUS_REQUIREMENT_MATCH)
    elif relevant or partial:
        status = S.PARTIALLY_SUPPORTED
    else:
        status = S.UNSUPPORTED
        reasons.append(R.LOW_RETRIEVAL_SUPPORT)
    return EvidenceAssessment(step.step_id,status,len(step.evidence or ()),tuple(sorted(relevant)),
                              missing,tuple(dict.fromkeys(signals)),tuple(reasons),bool(missing))
