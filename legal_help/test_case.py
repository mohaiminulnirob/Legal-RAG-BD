import json
import unittest
from unittest.mock import Mock, patch

import httpx
from . import case

SAMPLE = {"consent": True, "scenario": "Example only. What is a contract in Bangladesh?"}
DOC = dict(id="chunk1", title="Example statute", section="2",
           body="Fictional source used solely to check quote extraction. " * 12,
           url="https://bdlaws.minlaw.gov.bd/act-print-1.html")
PLAN = {"topic": "contract", "related": "agreement"}
ANSWER = dict(outcome="answer", explanation="A fictional explanation for testing.", first="E1",
              application="", second="NONE", question="", limitation="The facts remain unclear.")


def response(data, finish="stop"):
    return httpx.Response(200, json={"model": case.DEFAULT_MODEL, "choices": [
        {"finish_reason": finish, "message": {"content": json.dumps(data)}}]})


class CaseTests(unittest.TestCase):
    def setUp(self):
        self.lib = Mock()
        self.lib.search.return_value = [DOC]
        self.post = patch.object(case.httpx, "post").start()
        self.secret = patch.object(case, "key", return_value="example-mock-credential").start()
        patch.object(case, "next_call", 0).start()
        self.addCleanup(patch.stopall)

    def run_case(self, data):
        self.post.side_effect = [response(PLAN), response(data)]
        return case.analyze(SAMPLE, self.lib)

    def test_exact_citation(self):
        result = self.run_case(ANSWER)
        point = result["points"][0]
        self.assertIn(point["excerpt"], DOC["body"])
        self.assertEqual(point["source"], DOC)
        self.assertNotIn(self.secret.return_value, json.dumps(result))
        self.assertEqual(self.post.call_count, 2)

    def test_reject_invalid_references_and_unsafe_prose(self):
        for change in [dict(first="E987"), dict(first="NONE"), dict(explanation="Section 999 applies."),
                       dict(explanation="You will win this case."), dict(question="Contradiction?"),
                       dict(extra="unknown"), dict(outcome="uncertain")]:
            with self.assertRaises(case.Problem):
                self.run_case(dict(ANSWER, **change))

    def test_terminal(self):
        for status, question in [("uncertain", ""), ("clarify", "Was there an agreement?")]:
            result = self.run_case(dict(ANSWER, outcome=status, first="NONE", explanation="", question=question))
            self.assertEqual(result["points"], [])
            self.assertEqual(result["question"], question)

    def test_privacy_and_config(self):
        for data in [dict(SAMPLE, consent=False), dict(SAMPLE, scenario="Contact example@example.org"),
                     dict(SAMPLE, scenario="call 01712345678 for details")]:
            with self.assertRaises(case.Problem):
                case.analyze(data, self.lib)
        self.secret.return_value = ""
        with self.assertRaisesRegex(case.Problem, "GROQ_API_KEY"):
            case.analyze(SAMPLE, self.lib)
        self.post.assert_not_called()

    def test_empty_retrieval(self):
        self.lib.search.return_value = []
        self.post.return_value = response(PLAN)
        self.assertEqual(case.analyze(SAMPLE, self.lib)["outcome"], "uncertain")
        self.assertEqual(self.post.call_count, 1)

    def test_invalid_provider_output(self):
        for r in [response(PLAN, "length"), httpx.Response(200, text="invalid"),
                  httpx.Response(401), httpx.Response(503)]:
            self.post.return_value = r
            with self.assertRaises(case.Problem):
                case.analyze(SAMPLE, self.lib)

    def test_backoff(self):
        self.post.return_value = httpx.Response(429, headers={"retry-after": "120"})
        for _ in range(2):
            with self.assertRaises(case.Problem) as err:
                case.analyze(SAMPLE, self.lib)
            self.assertEqual(err.exception.status, 429)
        self.post.assert_called_once()
