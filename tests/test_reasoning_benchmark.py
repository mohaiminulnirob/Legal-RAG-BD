"""Structural and annotation consistency checks for the Phase 15 pilot."""

from __future__ import annotations

import copy
import json
import unittest
from pathlib import Path

from src.evaluation.reasoning_benchmark import (
    DEFAULT_BENCHMARK,
    DEFAULT_CORPUS,
    load_benchmark,
    validate_benchmark,
)


class ReasoningBenchmarkTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.dataset = load_benchmark()

    def assert_invalid(self, dataset: dict, message: str) -> None:
        with self.assertRaisesRegex(ValueError, message):
            validate_benchmark(dataset, validate_corpus=False)

    def test_pilot_loads_and_has_expected_size_and_categories(self) -> None:
        items = self.dataset["items"]
        self.assertGreaterEqual(len(items), 50)
        self.assertLessEqual(len(items), 100)
        self.assertGreaterEqual(len({item["category"] for item in items}), 8)

    def test_query_ids_are_unique(self) -> None:
        dataset = copy.deepcopy(self.dataset)
        dataset["items"][1]["query_id"] = dataset["items"][0]["query_id"]
        self.assert_invalid(dataset, "query_id=q001, field=query_id: duplicate query_id")

    def test_required_fields_are_enforced(self) -> None:
        dataset = copy.deepcopy(self.dataset)
        del dataset["items"][0]["rationale"]
        self.assert_invalid(dataset, "missing fields")

    def test_annotation_consistency_is_enforced(self) -> None:
        dataset = copy.deepcopy(self.dataset)
        answer = next(item for item in dataset["items"] if item["expected_outcome"] == "answer")
        answer["final_response_supported"] = False
        self.assert_invalid(dataset, "answer must be supported")

    def test_dependencies_must_point_to_prior_steps(self) -> None:
        dataset = copy.deepcopy(self.dataset)
        item = next(item for item in dataset["items"] if len(item["expected_reasoning_steps"]) > 1)
        item["expected_reasoning_steps"][0]["depends_on"] = [item["expected_reasoning_steps"][1]["step_id"]]
        self.assert_invalid(dataset, "dependencies must refer to earlier steps")

    def test_corpus_reference_metadata_is_checked(self) -> None:
        dataset = copy.deepcopy(self.dataset)
        item = next(item for item in dataset["items"] if item["expected_reasoning_steps"])
        evidence = next(step["relevant_evidence"][0] for step in item["expected_reasoning_steps"] if step["relevant_evidence"])
        evidence["section_id"] += "-wrong"
        with self.assertRaisesRegex(ValueError, "section_id mismatch"):
            validate_benchmark(dataset, corpus_path=DEFAULT_CORPUS, validate_corpus=True)

    def test_default_files_are_the_documented_artifacts(self) -> None:
        self.assertTrue(DEFAULT_BENCHMARK.is_file())
        self.assertTrue(DEFAULT_CORPUS.is_file())

    def test_errors_name_query_id_and_field(self) -> None:
        dataset = copy.deepcopy(self.dataset)
        dataset["items"][0]["clarification_necessary"] = "yes"
        with self.assertRaisesRegex(ValueError, r"query_id=q001.*clarification_necessary"):
            validate_benchmark(dataset, validate_corpus=False)


if __name__ == "__main__":
    unittest.main()
