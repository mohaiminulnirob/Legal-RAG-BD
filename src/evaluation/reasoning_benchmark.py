"""Load and validate the adaptive reasoning benchmark pilot."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any


DEFAULT_BENCHMARK = Path("data/benchmark/reasoning_queries.json")
DEFAULT_CORPUS = Path("data/processed/legal_sections_v2.json")
DEFAULT_REPORT = Path("data/benchmark/reasoning/validation_report.json")
OUTCOMES = {"answer", "clarify", "uncertainty", "stop", "out_of_scope"}
SUFFICIENCY = {"sufficient", "insufficient", "uncertain"}
FACT_DETECTION = {"explicit_in_query", "requires_external_annotation", "not_applicable"}
ISSUE_TYPES = {"offence", "punishment", "exception_or_defence", "procedural_rule", "statutory_provision", "legal_rule"}
EVIDENCE_TYPES = {
    "offence_definition", "offence_elements", "punishment_provision",
    "exception_or_defence_provision", "procedural_rule", "statutory_text", "relevant_legal_rule",
}
REQUIRED_ITEM_FIELDS = {
    "query_id", "category", "query", "expected_reasoning_steps",
    "required_evidence_sufficiency", "clarification_necessary", "required_user_facts",
    "fact_detection_status", "uncertainty_acknowledgement_expected", "expected_outcome",
    "final_response_supported", "rationale", "annotation_decision", "annotation",
}


def _require(condition: bool, message: str, *, field: str = "benchmark", query_id: str | None = None) -> None:
    if not condition:
        location = f"query_id={query_id}, field={field}" if query_id else f"field={field}"
        raise ValueError(f"{location}: {message}")


def validate_benchmark(
    dataset: Any,
    *,
    corpus_path: Path = DEFAULT_CORPUS,
    validate_corpus: bool = True,
) -> dict[str, Any]:
    """Validate dataset structure, annotation consistency, and corpus citations."""
    _require(isinstance(dataset, dict), "must be a JSON object", field="$root")
    _require(dataset.get("schema_version") == "1.0", "unsupported schema version", field="schema_version")
    _require(isinstance(dataset.get("dataset_version"), str) and dataset["dataset_version"].strip(), "is required", field="dataset_version")
    _require(isinstance(dataset.get("items"), list), "must be a list", field="items")
    items = dataset["items"]
    _require(50 <= len(items) <= 100, "pilot must contain between 50 and 100 items", field="items")

    corpus: dict[str, dict[str, Any]] = {}
    if validate_corpus:
        _require(corpus_path.is_file(), f"processed corpus not found: {corpus_path}", field="corpus")
        with corpus_path.open("r", encoding="utf-8") as source:
            corpus_data = json.load(source)
        _require(isinstance(corpus_data, list), "processed corpus must be a JSON list", field="corpus")
        corpus = {row.get("chunk_id"): row for row in corpus_data if isinstance(row, dict) and row.get("chunk_id")}

    query_ids: set[str] = set()
    for position, item in enumerate(items):
        prefix = f"items[{position}]"
        _require(isinstance(item, dict), f"{prefix} must be an object.")
        _require(REQUIRED_ITEM_FIELDS.issubset(item), f"missing fields {sorted(REQUIRED_ITEM_FIELDS - set(item))}", field=prefix)
        query_id = item["query_id"]
        _require(isinstance(query_id, str) and query_id.strip(), "must be a non-empty string", field=f"{prefix}.query_id")
        prefix = f"{prefix} (query_id={query_id})"
        _require(query_id not in query_ids, "duplicate query_id", field="query_id", query_id=query_id)
        query_ids.add(query_id)
        _require(isinstance(item["category"], str) and item["category"].strip(), f"{prefix}.category is required.")
        _require(isinstance(item["query"], str) and item["query"].strip(), f"{prefix}.query must be non-empty.")
        _require(isinstance(item["rationale"], str) and item["rationale"].strip(), f"{prefix}.rationale is required.")
        _require(isinstance(item["annotation_decision"], str) and item["annotation_decision"].strip(), f"{prefix}.annotation_decision is required.")

        sufficiency = item["required_evidence_sufficiency"]
        outcome = item["expected_outcome"]
        _require(sufficiency in SUFFICIENCY, "must be one of the supported sufficiency labels", field=f"{prefix}.required_evidence_sufficiency", query_id=query_id)
        _require(outcome in OUTCOMES, "must be one of the supported outcomes", field=f"{prefix}.expected_outcome", query_id=query_id)
        _require(isinstance(item["clarification_necessary"], bool), "must be boolean", field=f"{prefix}.clarification_necessary", query_id=query_id)
        _require(isinstance(item["uncertainty_acknowledgement_expected"], bool), "must be boolean", field=f"{prefix}.uncertainty_acknowledgement_expected", query_id=query_id)
        _require(item["fact_detection_status"] in FACT_DETECTION, "must be a supported fact-detection label", field=f"{prefix}.fact_detection_status", query_id=query_id)
        _require(isinstance(item["required_user_facts"], list) and all(isinstance(fact, str) and fact.strip() for fact in item["required_user_facts"]), "must be a list of non-empty strings", field=f"{prefix}.required_user_facts", query_id=query_id)
        final_supported = item["final_response_supported"]
        _require(final_supported is None or isinstance(final_supported, bool), "must be boolean or null", field=f"{prefix}.final_response_supported", query_id=query_id)

        if outcome == "answer":
            _require(sufficiency == "sufficient" and not item["clarification_necessary"], "answer requires sufficient evidence and no clarification", field=f"{prefix}.expected_outcome", query_id=query_id)
            _require(not item["uncertainty_acknowledgement_expected"] and final_supported is True, "answer must be supported and not marked uncertain", field=f"{prefix}.final_response_supported", query_id=query_id)
        elif outcome == "clarify":
            _require(item["clarification_necessary"] and item["required_user_facts"], "clarify requires a specific missing user fact", field=f"{prefix}.required_user_facts", query_id=query_id)
            _require(final_supported is None, "clarification has no final answer support label", field=f"{prefix}.final_response_supported", query_id=query_id)
        elif outcome == "uncertainty":
            _require(item["uncertainty_acknowledgement_expected"] and final_supported is False, "uncertainty requires acknowledgement and no supported conclusion", field=f"{prefix}.uncertainty_acknowledgement_expected", query_id=query_id)
        elif outcome == "out_of_scope":
            _require(not item["expected_reasoning_steps"], "out-of-scope items must not contain legal reasoning steps", field=f"{prefix}.expected_reasoning_steps", query_id=query_id)
            _require(final_supported is None and not item["clarification_necessary"], "out-of-scope items cannot have legal answer support or clarification labels", field=f"{prefix}.expected_outcome", query_id=query_id)
        if item["clarification_necessary"]:
            _require(bool(item["required_user_facts"]), "clarification needs at least one target fact", field=f"{prefix}.required_user_facts", query_id=query_id)
            if item["fact_detection_status"] == "not_applicable":
                _require(False, "clarification fact detection cannot be not_applicable", field=f"{prefix}.fact_detection_status", query_id=query_id)
        elif item["required_user_facts"]:
            _require(False, "required user facts exist but clarification_necessary is false", field=f"{prefix}.clarification_necessary", query_id=query_id)

        steps = item["expected_reasoning_steps"]
        _require(isinstance(steps, list), "must be a list", field=f"{prefix}.expected_reasoning_steps", query_id=query_id)
        step_ids: set[str] = set()
        all_evidence: list[tuple[str, dict[str, Any]]] = []
        for step_position, step in enumerate(steps):
            step_prefix = f"{prefix}.expected_reasoning_steps[{step_position}]"
            _require(isinstance(step, dict), "must be an object", field=step_prefix, query_id=query_id)
            required = {"step_id", "issue_type", "objective", "depends_on", "required_evidence_types", "relevant_evidence"}
            _require(required.issubset(step), f"missing fields {sorted(required - set(step))}", field=step_prefix, query_id=query_id)
            step_id = step["step_id"]
            _require(isinstance(step_id, str) and step_id and step_id not in step_ids, "must be unique and non-empty", field=f"{step_prefix}.step_id", query_id=query_id)
            _require(step["issue_type"] in ISSUE_TYPES, "unsupported issue type", field=f"{step_prefix}.issue_type", query_id=query_id)
            _require(isinstance(step["objective"], str) and step["objective"].strip(), "is required", field=f"{step_prefix}.objective", query_id=query_id)
            dependencies = step["depends_on"]
            _require(isinstance(dependencies, list) and all(dep in step_ids for dep in dependencies), "dependencies must refer to earlier steps only", field=f"{step_prefix}.depends_on", query_id=query_id)
            evidence_types = step["required_evidence_types"]
            _require(isinstance(evidence_types, list) and evidence_types and set(evidence_types).issubset(EVIDENCE_TYPES), "contains unsupported evidence types", field=f"{step_prefix}.required_evidence_types", query_id=query_id)
            _require(isinstance(step["relevant_evidence"], list), "must be a list", field=f"{step_prefix}.relevant_evidence", query_id=query_id)
            for evidence in step["relevant_evidence"]:
                evidence_prefix = f"{step_prefix}.relevant_evidence"
                _require(isinstance(evidence, dict), "must be an object", field=evidence_prefix, query_id=query_id)
                fields = {"chunk_id", "act_title", "section_id", "source_file", "source_url"}
                _require(fields.issubset(evidence), f"missing provenance fields {sorted(fields - set(evidence))}", field=evidence_prefix, query_id=query_id)
                for evidence_field in fields:
                    _require(isinstance(evidence[evidence_field], str) and evidence[evidence_field].strip(), "must be a non-empty string", field=f"{evidence_prefix}.{evidence_field}", query_id=query_id)
                all_evidence.append((step_prefix, evidence))
            step_ids.add(step_id)
        if outcome == "answer":
            _require(bool(steps), "answerable in-scope query needs expected steps", field=f"{prefix}.expected_reasoning_steps", query_id=query_id)

        annotation = item["annotation"]
        _require(isinstance(annotation, dict) and {"annotation_method", "legal_review", "source_verification"}.issubset(annotation), "annotation object is incomplete", field=f"{prefix}.annotation", query_id=query_id)
        review = annotation["legal_review"]
        _require(isinstance(review, dict) and review.get("status") in {"pending", "reviewed", "disagreement"}, f"{prefix} has invalid legal_review status.")
        if review["status"] == "reviewed":
            _require(bool(review.get("reviewer_ids")) and bool(review.get("reviewed_on")), f"{prefix}: reviewed items require reviewer IDs and date.")
        verification = annotation["source_verification"]
        _require(isinstance(verification, dict), f"{prefix}.source_verification must be an object.")
        if all_evidence:
            _require(verification.get("status") == "corpus_matched", f"{prefix}: cited records must be marked corpus_matched.")
        else:
            _require(verification.get("status") == "not_applicable", f"{prefix}: no-reference examples must be marked not_applicable.")
        for step_prefix, evidence in all_evidence:
            if validate_corpus:
                row = corpus.get(evidence["chunk_id"])
                evidence_prefix = f"{step_prefix}.relevant_evidence[{evidence['chunk_id']}]"
                row = corpus.get(evidence["chunk_id"])
                _require(row is not None, f"unknown chunk_id {evidence['chunk_id']}", field=f"{evidence_prefix}.chunk_id", query_id=query_id)
                _require(str(row.get("act_title")) == evidence["act_title"], "act_title mismatch with corpus", field=f"{evidence_prefix}.act_title", query_id=query_id)
                _require(str(row.get("section_id")) == evidence["section_id"], "section_id mismatch with corpus", field=f"{evidence_prefix}.section_id", query_id=query_id)
                _require(str(row.get("source_file")) == evidence["source_file"], "source_file mismatch with corpus", field=f"{evidence_prefix}.source_file", query_id=query_id)
                _require(str(row.get("source_url") or "") == evidence["source_url"], "source_url mismatch with corpus", field=f"{evidence_prefix}.source_url", query_id=query_id)

    return dataset


def load_benchmark(
    path: Path = DEFAULT_BENCHMARK,
    *,
    corpus_path: Path = DEFAULT_CORPUS,
    validate_corpus: bool = True,
) -> dict[str, Any]:
    """Load JSON and run all schema/annotation checks."""
    with path.open("r", encoding="utf-8-sig") as source:
        dataset = json.load(source)
    return validate_benchmark(dataset, corpus_path=corpus_path, validate_corpus=validate_corpus)


def validation_report(dataset: dict[str, Any], benchmark_path: Path, corpus_path: Path) -> dict[str, Any]:
    """Build a frozen, reproducible summary of the validated pilot inputs."""
    items = dataset["items"]
    benchmark_hash = hashlib.sha256(benchmark_path.read_bytes()).hexdigest()
    corpus_hash = hashlib.sha256(corpus_path.read_bytes()).hexdigest()
    categories: dict[str, int] = {}
    for item in items:
        categories[item["category"]] = categories.get(item["category"], 0) + 1
    return {
        "report_schema_version": "1.0",
        "dataset_version": dataset["dataset_version"],
        "query_count": len(items),
        "categories": dict(sorted(categories.items())),
        "validation": {
            "status": "passed",
            "checks": [
                "required fields and labels",
                "unique query IDs and step IDs",
                "step dependencies reference earlier steps",
                "annotation consistency including explicit clarification facts",
                "out-of-scope items contain no legal reasoning steps",
                "evidence chunk IDs and metadata match the selected corpus",
            ],
            "corpus_references_valid": True,
        },
        "inputs": {
            "benchmark": str(benchmark_path),
            "benchmark_sha256": benchmark_hash,
            "corpus": str(corpus_path),
            "corpus_sha256": corpus_hash,
        },
        "annotation_limits": {
            "legal_review": "pending",
            "corpus_matching_is_not_legal_validation": True,
            "sample_is_a_development_pilot_not_a_statistically_sufficient_test_set": True,
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate the adaptive reasoning benchmark and corpus references.")
    parser.add_argument("--benchmark", type=Path, default=DEFAULT_BENCHMARK)
    parser.add_argument("--corpus", type=Path, default=DEFAULT_CORPUS)
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    args = parser.parse_args()
    dataset = load_benchmark(args.benchmark, corpus_path=args.corpus)
    report = validation_report(dataset, args.benchmark, args.corpus)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
