"""Reject incomplete coordinator manifests before making any held-out data available."""
import re
KEYS='code baseline candidate corpus index sealed_dataset rubric budget ethics reviewers endpoints coordinator'.split()
def gate(digests,approved):
    if set(digests)!=set(KEYS) or not all(re.fullmatch('[0-9a-f]{64}',x) for x in digests.values()):
        raise ValueError('missing freeze')
    if digests!=approved:raise ValueError('unapproved change')
    return True
def reserve(path,digests,approved):
    gate(digests,approved)
    with path.open('x') as f:
        for k in KEYS:f.write(k+' '+digests[k]+'\n')
