# Adaptive Reasoning Benchmark Dataset Card

## Summary

- **File:** `../reasoning_queries.json`
- **Version:** 1.0.1 pilot
- **Size:** 55 manually assembled query scenarios
- **Category counts:** 21 direct lookups, 9 evidence-grounded retrieval, 6
  procedural questions, 5 multi-step cases, 3 ambiguous scenarios, 3 out-of-scope,
  2 insufficient-evidence, 2 missing-facts, and 4 other cases.
- **Domain:** Bangladesh legal information represented in the project's local
  processed legal-acts corpus
- **Primary uses:** Phase 15 schema/annotation pilot; later Phase 16 comparative
  evaluation and Phase 17 ablation/error analysis
- **Not intended for:** legal advice, production safety certification, or a
  statistically powered generalization claim

## Composition

The pilot includes direct lookups, procedural questions, multi-step queries,
ambiguous scenarios, explicitly missing facts, insufficient evidence,
competing-provision cases, and out-of-scope queries. Some items reuse query
wording and relevant chunk IDs from `retrieval_queries.json` to retain a
reproducible retrieval baseline; added cases test Phase 9-14 behavior.

## Provenance and verification

Legal chunk IDs and act/section/source metadata were matched against
`data/processed/legal_sections_v2.json`. The established 36-query retrieval
benchmark was read only and remains unchanged. Each item records source
references and annotation rationale.

**Independent legal-domain review is pending.** Local corpus checks verify
record identity and metadata, not whether the legal interpretation, current
law, or expected response is correct. The pilot must not be described as
legally validated until reviewers complete the workflow in
`annotation_guidelines.md`.

The frozen structural/source validation summary and SHA-256 input hashes are
recorded in `validation_report.json`. Re-run
`python -m src.evaluation.reasoning_benchmark` to validate and refresh the
report after an intentional dataset/corpus version change.

## Limitations

- 55 items are a small pilot, not a statistically sufficient test set.
- Many direct lookup items are adapted from the existing retrieval benchmark,
  so retrieval performance is not independent of prior development.
- Current system rules do not detect most unmentioned case facts. Items label
  explicit fact targets separately from facts needing an external annotator.
- `insufficient` and `uncertain` cases describe the gold scenario and its
  stated evidence, not a systematic audit of every law in the corpus.
- No human agreement statistic is available because independent review has not
  been completed.

## Maintenance

Increment the dataset version when annotations or items change. Keep reviewer
decisions, disagreement notes, and source/corpus version information with each
item. Do not modify the historic retrieval benchmark or its results as part of
this dataset.

### Version notes

- **1.0.1:** Corrected q002's expected step to a statutory-definition lookup
  (`Penal Code`, section 299); the query asks for the definition of culpable
  homicide, not its punishment. Independent legal review remains pending.
