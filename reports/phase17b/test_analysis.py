"""Run via unittest discover -s reports/phase17b from the project root."""
import json
import unittest

from analyze import DATA, TRACE, analyze, csv_text, location, matrix, outcome, summarize


class AnalysisTests(unittest.TestCase):
    def test_duplicate_ids_and_ranks(self):
        calls = [dict(step_id='s', chunk_ids=['a', 'a', 'b'])]
        label, ranks = location('s', {'a'}, {'a'}, calls)
        self.assertEqual(label, 'own_final')
        self.assertEqual([rank for _, _, rank, _ in ranks], [1, 2])

    def test_empty_gold(self):
        self.assertEqual(location(None, set(), set(), []), ('no_gold', []))

    def test_unmatched_and_no_call(self):
        calls = [dict(step_id='other', chunk_ids=['x'])]
        self.assertEqual(location(None, {'x'}, set(), calls)[0], 'other_call')
        self.assertEqual(location('planned', {'x'}, set(), calls)[0], 'no_call')
        self.assertEqual(location(None, {'y'}, set(), calls)[0], 'absent')

    def test_cross_step(self):
        calls = [dict(step_id='a', chunk_ids=['x']), dict(step_id='b', chunk_ids=['y'])]
        self.assertEqual(location('a', {'y'}, {'x'}, calls)[0], 'other_call')

    def test_retry_gain_and_loss(self):
        calls = [dict(step_id='s', chunk_ids=[x]) for x in ['a','b']]
        self.assertEqual(location('s', {'b'}, {'b'}, calls)[0], 'own_final')
        self.assertEqual(location('s', {'a'}, {'b'}, calls)[0], 'own_earlier_only')

    def test_partitions(self):
        self.assertEqual(outcome('clarify','clarify','answer',True), 'external_facts')
        self.assertEqual(outcome('answer','uncertainty','answer',False), 'raw_only')
        self.assertEqual(outcome('answer','uncertainty','uncertainty',False), 'conditioned_only')
        self.assertEqual(outcome('answer','answer','uncertainty',False), 'neither')
        self.assertEqual(outcome('answer','answer','answer',False), 'both_correct')
        self.assertEqual(matrix([('a','b'),('a','b')]), {'a':{'b':2}})

    def test_inconsistent_link_rejected(self):
        item = json.loads((DATA/'reasoning_queries.json').read_bytes())['items'][0]
        trace = json.loads(TRACE.read_bytes())['per_query'][0]
        trace['action_decisions'][0]['step_id'] = 'wrong'
        with self.assertRaises(ValueError):
            analyze([item], [trace])

    def test_frozen_reconciliation(self):
        items = json.loads((DATA/'reasoning_queries.json').read_bytes())['items']
        doc = json.loads(TRACE.read_bytes())
        tables = analyze(items, doc['per_query'])
        summary = summarize(doc, tables)
        self.assertEqual(summary['steps'], {'matched/own_final':28, 'matched/absent':10,
                         'matched/other_call':1, 'type_absent/other_call':17,
                         'type_absent/absent':4, 'occurrence_shortfall/other_call':2})
        self.assertEqual(summary['groups'], dict(both_correct=23, raw_only=20,
                         conditioned_only=3, neither=3, external_facts=6))
        self.assertEqual(summary['matrices']['comparable']['uncertainty']['answer'], 22)
        self.assertEqual(sum(bool(s['union_gold']) for s in tables[1]), 48)
        self.assertEqual(sum(bool(s['relevant_gold']) for s in tables[1]), 26)
        self.assertEqual(sum(p['expected_id'] is None for p in tables[3]), 21)
        self.assertEqual(csv_text(tables[0]), csv_text(analyze(items, doc['per_query'])[0]))
