"""Tests for evidence-aware Phase 16 comparison metrics."""

from types import SimpleNamespace
import unittest

from src.evaluation.reasoning_comparison import evidence_metrics, score_comparison
from src.reasoning.orchestrator import OrchestrationStatus


class ReasoningComparisonTests(unittest.TestCase):
    def test_evidence_metrics_use_unique_ranked_results(self) -> None:
        result = evidence_metrics(["gold-a", "gold-b"], ["gold-a", "gold-a", "other"], k=2)
        self.assertEqual(result["recall@2"], 0.5)
        self.assertEqual(result["precision@2"], 0.5)
        self.assertEqual(result["hit@2"], 1)
        self.assertEqual(result["retrieved_unique_count"], 2)

    def test_comparison_scores_matched_queries_and_discloses_limits(self) -> None:
        item = {
            "query_id": "q1", "category": "direct_legal_lookup", "expected_outcome": "answer",
            "fact_detection_status": "not_applicable",
            "required_user_facts": [],
            "expected_reasoning_steps": [{"step_id": "gold_step", "issue_type": "statutory_provision", "relevant_evidence": [{"chunk_id": "gold"}]}],
        }
        step = SimpleNamespace(step_id="step_1", issue_type=SimpleNamespace(value="statutory_provision"), required_evidence_types=("statutory_text",), evidence=({"chunk_id": "gold"},))
        state = SimpleNamespace(plan=SimpleNamespace(steps=(step,)), selected_actions=(), assessments=())
        adaptive = SimpleNamespace(status=OrchestrationStatus.COMPLETED, state=state, analysis=SimpleNamespace(kind=SimpleNamespace(value="section_lookup")))
        call = {"step_id": "step_1", "chunk_ids": ["other"], "query": "search", "top_k": 5, "candidate_k": 20}
        result = score_comparison([item], {"q1": ["gold"]}, {"q1": adaptive}, adaptive_calls={"q1": [call]})
        self.assertEqual(result["query_count"], 1)
        self.assertEqual(result["metrics"]["initial_retrieval"]["phase8_baseline"]["mean_recall@5"], 1.0)
        self.assertEqual(result["metrics"]["initial_retrieval"]["phase8_baseline"]["evidence_evaluable_count"], 1)
        self.assertEqual(result["metrics"]["initial_retrieval"]["phase14_adaptive"]["mean_recall@5"], 0.0)
        self.assertEqual(result["metrics"]["final_evidence_coverage"]["mean_recall"], 1.0)
        self.assertEqual(result["per_query"][0]["retrieval_cost"]["phase14_adaptive"]["call_count"], 1)
        self.assertEqual(result["metrics"]["adaptive_outcome_accuracy"], 1.0)
        self.assertEqual(result["per_query"][0]["per_step_evidence"][0]["match_status"], "matched")
        self.assertTrue(result["limitations"])

    def test_missing_gold_evidence_changes_action_target_to_uncertainty(self) -> None:
        item = {
            "query_id": "q2", "category": "direct_legal_lookup", "expected_outcome": "answer",
            "fact_detection_status": "not_applicable", "required_user_facts": [],
            "expected_reasoning_steps": [{"step_id": "gold_step", "issue_type": "statutory_provision", "relevant_evidence": [{"chunk_id": "gold"}]}],
        }
        step = SimpleNamespace(step_id="step_1", issue_type=SimpleNamespace(value="statutory_provision"), required_evidence_types=("statutory_text",), evidence=({"chunk_id": "other"},))
        state = SimpleNamespace(plan=SimpleNamespace(steps=(step,)), selected_actions=(), assessments=())
        adaptive = SimpleNamespace(status=OrchestrationStatus.UNCERTAINTY_ACKNOWLEDGED, state=state, analysis=SimpleNamespace(kind=SimpleNamespace(value="section_lookup")))
        result = score_comparison([item], {"q2": ["other"]}, {"q2": adaptive})
        row = result["per_query"][0]
        self.assertEqual(row["expected_outcome"], "answer")
        self.assertEqual(row["expected_outcome_given_retrieved_evidence"], "uncertainty")
        self.assertTrue(row["adaptive_outcome_correct"])


if __name__ == "__main__":
    unittest.main()
