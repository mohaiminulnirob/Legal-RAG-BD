"""Test experimental behavior, controls and provenance without live search."""
import sys
import unittest
from pathlib import Path
from dataclasses import replace

sys.path.insert(0,str(Path(__file__).resolve().parent))
from fixed import HERE, FROZEN, PLANS, ReasoningStep, IssueType, assess, assess_step, json
from analyze import analyze,stable
from checker import S,R


def record(text,k='a',section='7'):
    return dict(chunk_id=k,act_title='Test statute',section_id=section,source_file='fixture',
                section_content=text)


def task(*records, objective='Retrieve licensing rule',query='Which licensing conditions govern renewal?'):
    return ReasoningStep('s',IssueType.LEGAL_RULE,objective,'rule: '+query,
                         ('relevant_legal_rule',),evidence=records)


class CheckerTests(unittest.TestCase):
    def test_positive_general_rule_and_original(self):
        step=task(record('Licensing authorities shall publish renewal conditions.'))
        self.assertEqual(assess_step(step).status,S.UNCERTAIN)
        self.assertEqual(assess(step).status,S.SUPPORTED)
        self.assertEqual(assess_step(step).status,S.UNCERTAIN)

    def test_irrelevant_generic(self):
        self.assertEqual(assess(task(record('A court shall notify witnesses.'))).status,S.UNSUPPORTED)

    def test_objective_restriction_and_gaps(self):
        s=task(record('Every adult is competent to contract.'),objective='Capacity of contracting parties')
        self.assertEqual(assess(s).status,S.SUPPORTED)
        alt=assess(replace(s,objective='Rule governing free consent'))
        self.assertNotEqual(alt.status,S.SUPPORTED)
        self.assertEqual(alt.missing_requirements,('relevant_legal_rule',))

    def test_partial_requirement(self):
        s=task(record('Consent is documented in the register.'),objective='Rule on free consent')
        self.assertEqual(assess(s).status,S.PARTIALLY_SUPPORTED)

    def test_conflict_by_id_and_source(self):
        for key in ('a','b'):
            s=task(record('Licensing renewal shall be permitted.'),record('Licensing renewal is barred.',key))
            self.assertEqual(assess(s).status,S.UNCERTAIN)
            self.assertIn(R.CONFLICTING_EVIDENCE_RECORDS,assess(s).reason_codes)

    def test_repeal(self):
        a=assess(task(dict(record('Licensing renewal is required.'),is_repealed=True)))
        self.assertEqual(a.status,S.UNCERTAIN)
        self.assertEqual(a.relevant_evidence_ids,())

    def test_reference(self):
        s=task(record('Licensing authorities shall publish renewal conditions.'),query='Section 9 licensing renewal')
        self.assertNotEqual(assess(s).status,S.SUPPORTED)
        self.assertEqual(assess(replace(s,retrieval_query='rule: Section 7 licensing renewal')).status,S.SUPPORTED)

    def test_document_not_facts(self):
        a=assess(task(record('Licensing renewal conditions shall be published.')))
        self.assertEqual(a.relevant_evidence_ids,('a',))
        self.assertIn('factual_sufficiency:unassessed',a.support_signals)
        self.assertTrue(any('match:relevant_legal_rule:a' in s for s in a.support_signals))

    def test_missing_malformed_unknown(self):
        for s,reason in [(task(),R.NO_EVIDENCE),(task({}),R.MALFORMED_EVIDENCE),
                         (replace(task(record('body')),required_evidence_types=('unknown',)),R.UNKNOWN_REQUIREMENT)]:
            self.assertEqual(assess(s).status,S.UNCERTAIN)
            self.assertIn(reason,assess(s).reason_codes)

    def test_all_snapshots(self):
        rows=list(map(json.loads,(HERE/'stage_a.jsonl').read_bytes().splitlines()))
        self.assertEqual(len(rows),152)
        for r in rows:
            self.assertEqual(r['recorded'],r['reconstructed'])
            self.assertEqual(r['alternative']['evidence_count'],len(r['attached']))
            self.assertTrue(set(r['alternative']['relevant_evidence_ids'])<=set(r['attached']))

    def test_fresh_control_and_native_allocation(self):
        rows=list(map(json.loads,(HERE/'stage_b/runs.jsonl').read_bytes().splitlines()))
        self.assertEqual(len(rows),55)
        for row,old in zip(rows,map(json.loads,FROZEN.read_bytes().splitlines()),strict=True):
            self.assertEqual(len(row['arms']),4)
            for p in PLANS:
                self.assertEqual(stable(row['arms'][p+'_original']),stable(old[p]))
            for run in row['arms'].values():
                active={}
                for call,entry in zip(run['calls'],run['provenance'],strict=True):
                    native=active.setdefault(call['step_id'],{})
                    native.update(dict.fromkeys(call['chunk_ids']))
                    self.assertEqual(list(native),[x['chunk_id'] for x in entry['records']])
                for s in run['steps']:
                    self.assertEqual(list(active.get(s['step_id'],{})),[v['chunk_id'] for v in s['evidence']])

    def test_reports(self):
        dest=HERE/'stage_b'
        from paths import analyze_paths
        self.assertEqual((dest/'paths.json').read_bytes(),analyze_paths(dest).encode())
        for name,body in analyze(dest).items():
            self.assertEqual((dest/name).read_bytes(),body.encode())
