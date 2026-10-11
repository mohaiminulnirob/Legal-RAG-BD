"""Evidence-aware comparison of conventional and adaptive retrieval paths.

This first comparative run evaluates retrieved evidence and deterministic
terminal decisions. It deliberately does not claim to score legal prose or
answer correctness, which requires blinded human review.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter
from functools import partial
from pathlib import Path
from typing import Any, Callable, Sequence

from src.evaluation.reasoning_benchmark import load_benchmark
from src.analysis.query_analyzer import analyze_query
from src.reasoning.planner import build_reasoning_plan
from src.reasoning.orchestrator import OrchestrationResult, OrchestrationStatus, orchestrate
from src.reasoning.next_action import NextAction
from src.retrieval import dense, hybrid


def evidence_metrics(gold_ids: Sequence[str], retrieved_ids: Sequence[str], *, k: int = 5) -> dict[str, float | int]:
    """Compute per-query evidence metrics with empty-gold behavior defined."""
    gold = set(gold_ids)
    ranked = list(dict.fromkeys(retrieved_ids))
    selected = set(ranked[:k])
    hits = len(gold & selected)
    return {
        f"recall@{k}": hits / len(gold) if gold else 0.0,
        f"precision@{k}": hits / k,
        f"hit@{k}": int(hits > 0),
        "gold_evidence_count": len(gold),
        "retrieved_unique_count": len(ranked),
    }


def evidence_coverage_metrics(gold_ids: Sequence[str], retrieved_ids: Sequence[str]) -> dict[str, float | int]:
    """Score an untruncated final evidence set without calling it top-k recall."""
    gold = set(gold_ids)
    retrieved = set(retrieved_ids)
    hits = len(gold & retrieved)
    return {
        "recall": hits / len(gold) if gold else 0.0,
        "precision": hits / len(retrieved) if retrieved else 0.0,
        "hit": int(hits > 0),
        "gold_evidence_count": len(gold),
        "retrieved_unique_count": len(retrieved),
    }


def _gold_ids(item: dict[str, Any]) -> list[str]:
    return list(dict.fromkeys(
        evidence["chunk_id"]
        for step in item["expected_reasoning_steps"]
        for evidence in step["relevant_evidence"]
    ))


def _phase14_outcome(result: OrchestrationResult) -> str:
    if result.status == OrchestrationStatus.NO_REASONING_STEPS:
        return "out_of_scope"
    if result.status == OrchestrationStatus.AWAITING_CLARIFICATION:
        return "clarify"
    if result.status == OrchestrationStatus.UNCERTAINTY_ACKNOWLEDGED:
        return "uncertainty"
    if result.status == OrchestrationStatus.STOPPED:
        return "stop"
    if any(item.action == NextAction.CLARIFY for item in result.state.selected_actions):
        return "clarify"
    return "answer"


def score_comparison(
    items: Sequence[dict[str, Any]],
    baseline_results: dict[str, Sequence[str]],
    adaptive_results: dict[str, OrchestrationResult],
    *,
    adaptive_calls: dict[str, Sequence[dict[str, Any]]] | None = None,
    k: int = 5,
) -> dict[str, Any]:
    """Score distinct initial, per-step, final-coverage, and cost measures."""
    adaptive_calls = adaptive_calls or {}
    rows: list[dict[str, Any]] = []
    for item in items:
        query_id = item["query_id"]
        gold = _gold_ids(item)
        baseline_ids = list(baseline_results.get(query_id, ()))
        adaptive = adaptive_results[query_id]
        final_ids = list(dict.fromkeys(
            record["chunk_id"]
            for step in adaptive.state.plan.steps
            for record in step.evidence
            if isinstance(record.get("chunk_id"), str)
        ))
        calls = list(adaptive_calls.get(query_id, ()))
        initial_adaptive_ids = list(calls[0]["chunk_ids"]) if calls else []
        first_call_by_step: dict[str, dict[str, Any]] = {}
        for call in calls:
            step_id = call.get("step_id")
            if isinstance(step_id, str):
                first_call_by_step.setdefault(step_id, call)

        expected_by_type: dict[str, list[dict[str, Any]]] = {}
        actual_by_type: dict[str, list[Any]] = {}
        for expected_step in item["expected_reasoning_steps"]:
            expected_by_type.setdefault(expected_step["issue_type"], []).append(expected_step)
        for actual_step in adaptive.state.plan.steps:
            actual_by_type.setdefault(actual_step.issue_type.value, []).append(actual_step)
        per_step: list[dict[str, Any]] = []
        for issue_type, expected_steps in expected_by_type.items():
            actual_steps = actual_by_type.get(issue_type, [])
            for index, expected_step in enumerate(expected_steps):
                gold_step_ids = [record["chunk_id"] for record in expected_step["relevant_evidence"]]
                actual_step = actual_steps[index] if index < len(actual_steps) else None
                actual_call = first_call_by_step.get(actual_step.step_id) if actual_step else None
                step_final_ids = [record["chunk_id"] for record in actual_step.evidence] if actual_step else []
                per_step.append({
                    "benchmark_step_id": expected_step["step_id"],
                    "issue_type": issue_type,
                    "system_step_id": actual_step.step_id if actual_step else None,
                    "gold_evidence_ids": gold_step_ids,
                    "initial_retrieval_ids": list(actual_call["chunk_ids"]) if actual_call else [],
                    "final_retrieved_ids": step_final_ids,
                    "gold_hit_final": bool(set(gold_step_ids) & set(step_final_ids)),
                    "initial_retrieval": evidence_metrics(gold_step_ids, actual_call["chunk_ids"] if actual_call else [], k=k),
                    "final_coverage": evidence_coverage_metrics(gold_step_ids, step_final_ids),
                    "match_status": "matched" if actual_step else "no_matching_system_step",
                })
        expected_outcome = item["expected_outcome"]
        adaptive_outcome = _phase14_outcome(adaptive)
        facts_are_external = item["fact_detection_status"] == "requires_external_annotation"
        expected_clarify_unobservable = expected_outcome == "clarify" and facts_are_external
        conditional_expected_outcome = expected_outcome
        if expected_outcome == "answer" and per_step:
            gold_steps = [step for step in per_step if step["gold_evidence_ids"]]
            if gold_steps and not all(step["gold_hit_final"] for step in gold_steps):
                # A system without the annotated evidence should acknowledge
                # that support is unresolved rather than be penalized for not
                # answering the benchmark's ideal-evidence outcome.
                conditional_expected_outcome = "uncertainty"
        last_assessment_by_step: dict[str, Any] = {}
        for assessment in adaptive.state.assessments:
            last_assessment_by_step[assessment.step_id] = assessment
        failure_stage = None
        if adaptive_outcome != conditional_expected_outcome:
            if expected_outcome != "out_of_scope" and not adaptive.state.plan.steps:
                failure_stage = "classification_or_planning"
            elif expected_outcome == "clarify" and facts_are_external:
                failure_stage = "missing_fact_information_not_supplied"
            elif adaptive_outcome == "uncertainty":
                failure_stage = "sufficiency_or_next_action_policy"
            else:
                failure_stage = "planning_or_next_action_policy"
        rows.append({
            "query_id": query_id,
            "category": item["category"],
            "gold_evidence_ids": gold,
            "baseline_evidence_ids": baseline_ids,
            "adaptive_initial_evidence_ids": initial_adaptive_ids,
            "adaptive_final_evidence_ids": final_ids,
            "initial_retrieval": {
                "phase8_baseline": evidence_metrics(gold, baseline_ids, k=k),
                "phase14_adaptive": evidence_metrics(gold, initial_adaptive_ids, k=k),
            },
            "final_evidence_coverage": evidence_coverage_metrics(gold, final_ids),
            "per_step_evidence": per_step,
            "retrieval_cost": {
                "phase8_baseline": {
                    "call_count": 1,
                    "total_records_returned": len(baseline_ids),
                    "unique_records_returned": len(set(baseline_ids)),
                },
                "phase14_adaptive": {
                    "call_count": len(calls),
                    "total_records_returned": sum(len(call["chunk_ids"]) for call in calls),
                    "unique_records_returned": len({chunk_id for call in calls for chunk_id in call["chunk_ids"]}),
                    "calls": calls,
                },
            },
            "expected_outcome": expected_outcome,
            "expected_outcome_given_retrieved_evidence": conditional_expected_outcome,
            "required_user_facts": list(item["required_user_facts"]),
            "fact_detection_status": item["fact_detection_status"],
            "adaptive_outcome": adaptive_outcome,
            "adaptive_outcome_correct": adaptive_outcome == conditional_expected_outcome,
            "adaptive_outcome_matches_annotation": adaptive_outcome == expected_outcome,
            "clarification_facts_supplied": False,
            "clarification_expected_but_unobservable": expected_clarify_unobservable,
            "failure_stage": failure_stage,
            "reasoning_state": adaptive.status.value,
            "selected_actions": [decision.action.value for decision in adaptive.state.selected_actions],
            "action_decisions": [decision.to_dict() for decision in adaptive.state.selected_actions],
            "analysis_kind": adaptive.analysis.kind.value,
            "planned_steps": [
                {"step_id": step.step_id, "issue_type": step.issue_type.value, "required_evidence_types": list(step.required_evidence_types)}
                for step in adaptive.state.plan.steps
            ],
            "assessments": [assessment.to_dict() for assessment in last_assessment_by_step.values()],
        })

    def aggregate(
        metric_rows: Sequence[dict[str, Any]],
        selector: Callable[[dict[str, Any]], dict[str, Any]],
        *,
        recall_key: str = f"recall@{k}",
        precision_key: str = f"precision@{k}",
        hit_key: str = f"hit@{k}",
    ) -> dict[str, float | int]:
        values = [selector(row) for row in metric_rows]
        evaluated = [value for value in values if value["gold_evidence_count"] > 0]
        recall_label = recall_key
        precision_label = precision_key
        hit_label = hit_key.replace("hit", "hit_rate")
        if not evaluated:
            return {"evidence_evaluable_count": 0, f"mean_{recall_label}": 0.0, f"mean_{precision_label}": 0.0, hit_label: 0.0}
        return {
            "evidence_evaluable_count": len(evaluated),
            f"mean_{recall_label}": sum(value[recall_key] for value in evaluated) / len(evaluated),
            f"mean_{precision_label}": sum(value[precision_key] for value in evaluated) / len(evaluated),
            hit_label: sum(value[hit_key] for value in evaluated) / len(evaluated),
        }

    category_counts = Counter(row["category"] for row in rows)
    confusion: dict[str, dict[str, int]] = {}
    annotation_confusion: dict[str, dict[str, int]] = {}
    for row in rows:
        expected = row["expected_outcome_given_retrieved_evidence"]
        predicted = row["adaptive_outcome"]
        confusion.setdefault(expected, {})[predicted] = confusion.setdefault(expected, {}).get(predicted, 0) + 1
        annotated = row["expected_outcome"]
        annotation_confusion.setdefault(annotated, {})[predicted] = annotation_confusion.setdefault(annotated, {}).get(predicted, 0) + 1
    group_fields = ("expected_outcome", "adaptive_outcome", "category", "failure_stage")
    failure_analysis: dict[str, list[dict[str, Any]]] = {}
    for field in group_fields:
        groups: dict[str, list[str]] = {}
        for row in rows:
            key = row[field] or "no_failure"
            groups.setdefault(key, []).append(row["query_id"])
        failure_analysis[field] = [
            {"label": label, "count": len(query_ids), "query_ids": query_ids}
            for label, query_ids in sorted(groups.items())
        ]

    per_step_rows = [step for row in rows for step in row["per_step_evidence"]]
    per_step_evaluable = [step for step in per_step_rows if step["gold_evidence_ids"]]
    clarification_expected_external = [row for row in rows if row["clarification_expected_but_unobservable"]]
    scorable_outcomes = [row for row in rows if not row["clarification_expected_but_unobservable"]]
    total_retrieval_calls = sum(row["retrieval_cost"]["phase14_adaptive"]["call_count"] for row in rows)
    return {
        "schema_version": "1.0",
        "query_count": len(rows),
        "metric_definitions": {
            "initial_retrieval": "Recall/precision/Hit at k from baseline top-k and the adaptive system's first retrieval call only.",
            "per_step_evidence": "Each expected step is matched to a system step of the same issue type and occurrence order; reports first-call metrics and final attached evidence coverage.",
            "final_evidence_coverage": "Union of final evidence attached to all adaptive steps after retries, evaluated against the item's gold evidence set without a top-k truncation.",
            "retrieval_cost": "Calls and returned/unique records across adaptive step retrieval and retries.",
        },
        "metrics": {
            "initial_retrieval": {
                "phase8_baseline": aggregate(rows, lambda row: row["initial_retrieval"]["phase8_baseline"]),
                "phase14_adaptive": aggregate(rows, lambda row: row["initial_retrieval"]["phase14_adaptive"]),
            },
            "final_evidence_coverage": aggregate(rows, lambda row: row["final_evidence_coverage"], recall_key="recall", precision_key="precision", hit_key="hit"),
            "per_step_initial_retrieval": aggregate(per_step_evaluable, lambda row: row["initial_retrieval"]),
            "per_step_final_coverage": aggregate(per_step_evaluable, lambda row: row["final_coverage"], recall_key="recall", precision_key="precision", hit_key="hit"),
            "adaptive_retrieval_cost": {
                "total_calls": total_retrieval_calls,
                "mean_calls_per_query": total_retrieval_calls / len(rows),
                "total_records_returned": sum(row["retrieval_cost"]["phase14_adaptive"]["total_records_returned"] for row in rows),
                "total_unique_records_returned": sum(row["retrieval_cost"]["phase14_adaptive"]["unique_records_returned"] for row in rows),
                "mean_unique_records_per_query": sum(row["retrieval_cost"]["phase14_adaptive"]["unique_records_returned"] for row in rows) / len(rows),
            },
            "phase8_retrieval_cost": {
                "total_calls": sum(row["retrieval_cost"]["phase8_baseline"]["call_count"] for row in rows),
                "mean_calls_per_query": sum(row["retrieval_cost"]["phase8_baseline"]["call_count"] for row in rows) / len(rows),
                "total_records_returned": sum(row["retrieval_cost"]["phase8_baseline"]["total_records_returned"] for row in rows),
                "total_unique_records_returned": sum(row["retrieval_cost"]["phase8_baseline"]["unique_records_returned"] for row in rows),
                "mean_unique_records_per_query": sum(row["retrieval_cost"]["phase8_baseline"]["unique_records_returned"] for row in rows) / len(rows),
            },
            "adaptive_outcome_accuracy": sum(row["adaptive_outcome_correct"] for row in rows) / len(rows),
            "adaptive_outcome_accuracy_information_comparable": sum(row["adaptive_outcome_correct"] for row in scorable_outcomes) / len(scorable_outcomes) if scorable_outcomes else None,
            "adaptive_outcome_confusion": {label: dict(sorted(counts.items())) for label, counts in sorted(confusion.items())},
            "adaptive_outcome_confusion_vs_annotations": {label: dict(sorted(counts.items())) for label, counts in sorted(annotation_confusion.items())},
            "adaptive_outcome_accuracy_vs_annotations": sum(row["adaptive_outcome_matches_annotation"] for row in rows) / len(rows),
            "clarification_gold_facts_not_supplied_cases": len(clarification_expected_external),
        },
        "category_counts": dict(sorted(category_counts.items())),
        "failure_analysis": failure_analysis,
        "limitations": [
            "Evidence metrics use manually assigned corpus chunk IDs; gold annotations have not received independent legal review.",
            "Phase 8 baseline outcome accuracy and generated-answer quality are not scored because this baseline has no deterministic decision labels and answer scoring requires human review.",
            "The current Phase 14 run receives no oracle missing-fact annotations; clarification performance measures facts surfaced by the system's existing rules only.",
            "For annotated answer cases whose gold evidence is absent from the adaptive final evidence set, evidence-conditioned outcome scoring expects uncertainty; raw annotation outcome accuracy is reported separately.",
            "Per-step matching uses issue type and occurrence order; it does not establish that system and gold step wording are semantically equivalent.",
            "This is a development pilot, not a statistically sufficient or held-out test set.",
        ],
        "per_query": rows,
    }


def run_comparison(
    items: Sequence[dict[str, Any]],
    *,
    top_k: int = 5,
    candidate_k: int = 20,
    bm25_index: Path = Path("data/processed/bm25_index.pkl"),
    dense_database: Path = Path("chroma_db"),
    embedding_model: Any | None = None,
    baseline_search: Callable[..., list[dict[str, Any]]] | None = None,
    adaptive_run: Callable[..., OrchestrationResult] = orchestrate,
    progress_callback: Callable[[int, int, dict[str, Any]], None] | None = None,
) -> dict[str, Any]:
    """Run both retrieval paths over the same ordered benchmark items."""
    model = embedding_model or dense.create_embedding_model()
    if baseline_search is None:
        baseline_search = partial(hybrid.search, bm25_index=bm25_index, dense_database=dense_database)
    adaptive_search = partial(hybrid.search, bm25_index=bm25_index, dense_database=dense_database)
    baseline_results: dict[str, Sequence[str]] = {}
    adaptive_results: dict[str, OrchestrationResult] = {}
    adaptive_calls: dict[str, list[dict[str, Any]]] = {}
    for index, item in enumerate(items, start=1):
        query = item["query"]
        baseline = baseline_search(query, top_k=top_k, candidate_k=candidate_k, model=model)
        baseline_results[item["query_id"]] = [record["chunk_id"] for record in baseline if record.get("chunk_id")]
        planned_steps = build_reasoning_plan(analyze_query(query)).steps
        calls: list[dict[str, Any]] = []

        def recording_search(retrieval_query: str, **options: Any) -> list[dict[str, Any]]:
            records = adaptive_search(retrieval_query, **options)
            matched_step = next((step for step in planned_steps if retrieval_query.startswith(step.retrieval_query)), None)
            calls.append({
                "step_id": matched_step.step_id if matched_step else None,
                "query": retrieval_query,
                "top_k": options.get("top_k"),
                "candidate_k": options.get("candidate_k"),
                "chunk_ids": [record["chunk_id"] for record in records if record.get("chunk_id")],
            })
            return records

        adaptive_results[item["query_id"]] = adaptive_run(
            query,
            search_fn=recording_search,
            retrieval_model=model,
            top_k=top_k,
            candidate_k=candidate_k,
            bm25_index=bm25_index,
            dense_database=dense_database,
            max_retrieval_attempts=2,
            max_clarification_attempts=1,
        )
        adaptive_calls[item["query_id"]] = calls
        if progress_callback is not None:
            partial_result = score_comparison(items[:index], baseline_results, adaptive_results, adaptive_calls=adaptive_calls, k=top_k)
            progress_callback(index, len(items), partial_result)
    return score_comparison(items, baseline_results, adaptive_results, adaptive_calls=adaptive_calls, k=top_k)


def main() -> None:
    parser = argparse.ArgumentParser(description="Compare Phase 8 baseline and Phase 14 adaptive reasoning on the reasoning benchmark.")
    parser.add_argument("--benchmark", type=Path, default=Path("data/benchmark/reasoning_queries.json"))
    parser.add_argument("--output", type=Path, default=Path("data/benchmark/reasoning/results/phase16_comparison_corrected.json"))
    parser.add_argument("--top-k", type=int, default=5)
    parser.add_argument("--candidate-k", type=int, default=20)
    parser.add_argument("--bm25-index", type=Path, default=Path("data/processed/bm25_index.pkl"))
    parser.add_argument("--dense-database", type=Path, default=Path("chroma_db"))
    parser.add_argument("--model", help="Embedding model override")
    args = parser.parse_args()
    if args.top_k < 1 or args.candidate_k < args.top_k:
        parser.error("Require 1 <= top-k <= candidate-k.")
    dataset = load_benchmark(args.benchmark)
    model = dense.create_embedding_model(args.model or dense.MODEL_NAME)
    benchmark_hash = hashlib.sha256(args.benchmark.read_bytes()).hexdigest()

    def save_checkpoint(completed: int, total: int, result: dict[str, Any]) -> None:
        result["comparison_version"] = "1.1"
        result["dataset_version"] = dataset["dataset_version"]
        result["benchmark_sha256"] = benchmark_hash
        result["retrieval_settings"] = {"top_k": args.top_k, "candidate_k": args.candidate_k}
        result["run_status"] = "in_progress" if completed < total else "complete"
        result["progress"] = {"completed_queries": completed, "total_queries": total}
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    result = run_comparison(
        dataset["items"], top_k=args.top_k, candidate_k=args.candidate_k,
        bm25_index=args.bm25_index, dense_database=args.dense_database,
        embedding_model=model, progress_callback=save_checkpoint,
    )
    save_checkpoint(result["query_count"], result["query_count"], result)
    print(json.dumps({"query_count": result["query_count"], "metrics": result["metrics"], "output": str(args.output)}, indent=2))


if __name__ == "__main__":
    main()
