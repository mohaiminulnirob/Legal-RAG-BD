"""Matching sees only question, objective text, issue types and ordered local IDs."""
from dataclasses import dataclass
import re


@dataclass(frozen=True)
class Step:
    key: str
    issue: str
    objective: str


def extension(mode, question, expected, planned):
    if mode == 'compatible':
        if expected.issue == 'legal_rule' and planned.issue in {'offence', 'statutory_provision'}:
            return 'general rule to specialized provision'
    if mode == 'text':
        if expected.objective not in {
            'Retrieve the legal rule relevant to the query',
            'Retrieve the statutory provision relevant to the query',
        }:
            return None
        for noun, issue, phrase in [('offence', 'offence', 'offence provisions'),
                                    ('provision', 'statutory_provision', 'referenced provision')]:
            pattern = r'\b(?:what|which) ' + noun + r'\b[^?]*\?\s*$'
            if (planned.issue == issue and phrase in planned.objective.lower()
                    and re.search(pattern, question, re.I)):
                return 'explicit request for ' + noun
    return None


def align(mode, question, expected, planned):
    """Lock exact type/occurrence first. Never break ties using evidence."""
    if mode not in {'exact', 'compatible', 'text'}:
        raise ValueError(mode)
    for seq in (expected, planned):
        if len({s.key for s in seq}) != len(seq):
            raise ValueError('duplicate local ID')
    available = list(planned)
    result = {}
    for e in expected:
        p = next((p for p in available if p.issue == e.issue), None)
        if p:
            result[e.key] = (p.key, 'exact occurrence')
            available.remove(p)
    remaining = [s for s in expected if s.key not in result]
    if len(remaining) == len(available) == 1 and (
            mode == 'compatible' or len(expected) == len(planned) == 1):
        reason = extension(mode, question, remaining[0], available[0])
        if reason:
            result[remaining[0].key] = (available[0].key, reason)
    return result
