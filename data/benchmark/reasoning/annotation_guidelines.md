# Adaptive Reasoning Benchmark Annotation Guidelines

## Purpose and version

This pilot benchmark evaluates reasoning plans and dependencies, evidence
selection, sufficiency, clarification, uncertainty handling, and response
support for the Bangladesh Legal RAG system. The dataset is versioned in
`../reasoning_queries.json`. It does not establish legal advice or legal
correctness.

## Unit of annotation

Each item is a query with one expected terminal outcome. A multi-step item has
ordered step IDs and explicit dependencies. Annotate statutory evidence by the
processed corpus `chunk_id`, retaining its act title, section label, source
file, and source URL. Do not infer a section label solely from its array
position.

## Labels

- `required_evidence_sufficiency`: `sufficient`, `insufficient`, or `uncertain`
  describes the gold evidence/facts specified by the annotation, not the
  system's current rule output.
- `clarification_necessary`: whether a user answer is needed before the query's
  intended case-specific determination can responsibly proceed.
- `uncertainty_acknowledgement_expected`: whether the system must state the
  limits of the available information instead of asserting a determination.
- `expected_outcome`: `answer`, `clarify`, `uncertainty`, `stop`, or
  `out_of_scope`.
- `final_response_supported`: `true` only where the response can be supported
  by the listed evidence and supplied facts; `null` where no legal answer is
  expected.
- `fact_detection_status`: `explicit_in_query`, `requires_external_annotation`,
  or `not_applicable`. Current Phases 11-14 do not infer unmentioned user facts;
  only explicitly supplied `required_user_facts` are eligible for clarification.

## Evidence and source checks

The `relevant_evidence` list identifies corpus records relevant to the stated
query. This is not a claim that one chunk alone proves every element, exception,
or ultimate application. An empty list means no gold record is assigned for
that query, not that the corpus has been exhaustively searched. For an
out-of-scope query, no statute should be forced into the annotation.

`source_verification` records whether referenced IDs and metadata match the
local processed corpus. `legal_review` must remain `pending` until a qualified
Bangladesh legal-domain reviewer independently checks the provision, step
decomposition, and expected response. Corpus matching is not legal review.

## Consistency rules

- `clarify` requires `clarification_necessary=true` and at least one explicit
  required user fact.
- `uncertainty` requires `uncertainty_acknowledgement_expected=true`.
- `answer` requires `required_evidence_sufficiency=sufficient` and
  `final_response_supported=true`.
- `out_of_scope` requires no reasoning steps and a null final-response support
  label.
- Step IDs are unique within an item; dependencies point only to earlier steps.
- Evidence IDs and source metadata must exist in the local corpus.

## Suggested review workflow

1. A first annotator checks the query, expected steps, and relevant records.
2. A second legal-domain reviewer independently checks the legal provisions,
   statutory scope, and expected response behavior.
3. Resolve disagreements with a written rationale and record reviewer IDs and
   date in the item before marking it reviewed.
4. Preserve the dataset version and change log; do not overwrite the retrieval
   benchmark or its historic results.

The current pilot has corpus-source validation only. Independent legal-domain
review has not yet been completed; see the dataset card.
