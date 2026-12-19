# Project Status

This is the living implementation record for the Bangladesh Legal RAG project.
Update it whenever code, dependencies, data artifacts, tests, or project structure change.

Last updated: 2026-12-19

## Current phase

**Final pre-manuscript handover complete.** The [handover index](reports/final_handover/RESEARCH_JOURNEY.md) connects the full experiment register, methodology, diagrams and independent review procedures. Use the [archive-aware checksum instructions](reports/final_handover/REPRODUCIBILITY.md) for the historical documents. No further architecture or generation work is active.

**Phase 19C.2 closed at the pre-manuscript checkpoint.** The [final experiment](reports/phase19c2/REPORT.md) exhausted Free requests after 15 attempts. Seven hosted abstentions and five local responses passed across 24 scheduled assignments. Eight HTTP 400s affected 11 assignments and q050 conventional was unattempted. No valid substantive answers. The acceptance requirements cannot be met. No full run, retuning or integration.

The [new verifier](reports/phase19c2/verify.py) covers the frozen protocol, prior archives, two blank 22-item review packets and results. All 220 existing tests passed with the original empty-cache fixture plus 11 new tests. See [reproduction notes](reports/phase19c2/REPRODUCE.md) for the populated-cache failure. Independent legal assessment, corpus verification and authorized sealed confirmation remain outstanding. No Phase 21.

## Previous checkpoint

**Phase 19C.1 hosted pilot completed. The frozen gate failed. This generation version is closed and the full study was not run.**

The [hosted report](reports/hosted19c/REPORT.md) records 13 free requests, 16 completed outputs, 16 schema passes and three strict passes. No retuning, changes to the default system or production integration occurred. The [current verifier](reports/hosted19c/verify_hosted.py) covers the archived document versions and pilot packets.

See the [research report](FINAL_RESEARCH_REPORT.md), [readiness assessment](MANUSCRIPT_READINESS.md), [technical guide](reports/phase20e/GUIDE.md) and [tables](reports/phase20e/INDEX.md). The research candidate uses repeated-objective planning with native controls. On 55 development questions it gained six exact step hits across four questions. Raw action agreement dropped from 43 to 42 while common fixed agreement rose from 26 to 27. Hosted technical checks do not supply legal quality scores.

The [Phase 18C report](reports/phase18c/REPORT.md) covers frozen reassessment and fresh execution with both planners. All four arms used native attribution. The [Phase 18B allocator](reports/phase18b/REPORT.md) remains isolated.

The [Phase 17D verification report](reports/phase17d/REPORT.md) covers reviewer intake, agreement, release integrity, offline rescoring and planned research controls. No human responses or adjudicated mappings are available.

The [Phase 17C comparison](reports/phase17c/REPORT.md) builds on the [failure analysis](reports/phase17b/REPORT.md) of 55 queries, 62 expected steps, 60 planned steps and 74 calls. Only scoring rules varied in Phase 17C.

Phase 8 conventional baseline remains available as the comparison system.

## Completed work

| Date | Area | Result | Verification |
| --- | --- | --- | --- |
| 2026-09-08 | Project setup | Created the source, data, test, and Chroma storage directory structure. | Directory structure inspected. |
| 2026-09-08 | Python environment | Created `.venv` and installed the initial preprocessing and BM25 packages. | Package versions frozen in `requirements.txt`. |
| 2026-09-08 | Ingestion | Added `src/ingestion/preprocess.py`, a schema-aware section-level normalizer. | CLI and in-memory normalization smoke test passed. |
| 2026-09-09 | Dataset inspection | Confirmed the raw contextualized dataset contains 1,484 acts and 35,633 sections. | Read-only schema inspection completed. |
| 2026-09-09 | Preprocessing | Generated `data/processed/legal_sections.json` from the raw dataset. | 35,633 records with unique `chunk_id` values validated. |
| 2026-09-09 | BM25 retrieval | Added a persistent BM25 index builder and command-line search interface. | Unit tests passed; targeted Penal Code section 302 query returned section 302 first. |
| 2026-09-09 | BM25 indexing | Built `data/processed/bm25_index.pkl` from the non-empty processed legal sections. | 35,630 sections indexed; saved index inspected. |
| 2026-09-09 | Dense retrieval | Added Chroma-backed dense retrieval, a semantic-search CLI, and deterministic retrieval tests. | Dense retrieval test passes using a local test embedder. |
| 2026-09-09 | Embedding model | Downloaded and verified the local `BAAI/bge-small-en-v1.5` model cache. | Model loads successfully and produces 384-dimensional normalized vectors. |
| 2026-09-09 | Dense indexing | Started the full CPU batch embedding job for non-empty legal sections. | Persistent Chroma collection is being populated in `chroma_db/`. |
| 2026-09-10 | Dense indexing | Completed the production Chroma build. | 35,630 non-empty legal sections persist in the collection. |
| 2026-09-10 | Hybrid retrieval | Added BM25+dense Reciprocal Rank Fusion (RRF), an analysis-aware CLI, and unit tests. | Four hybrid tests and end-to-end retrieval test pass. |
| 2026-09-10 | Retrieval benchmark | Added a manually curated benchmark of 36 statute-grounded queries across criminal, contract, evidence, and procedure law. | All query IDs and relevant chunk IDs validated against the processed dataset. |
| 2026-09-10 | Retrieval evaluation | Added a reproducible evaluator for BM25, dense, and hybrid RRF. | Per-query and aggregate JSON results exported; all metric tests pass. |
| 2026-09-10 | Cross-encoder reranking | Added a hybrid-candidate reranker using `cross-encoder/ms-marco-MiniLM-L-6-v2`. | Three deterministic reranker tests pass; production model loads from project-local cache. |
| 2026-09-10 | Reranker evaluation | Started an apples-to-apples four-retriever run on the 36-query benchmark. | CPU background worker is scoring the hybrid top-20 candidates per query. |
| 2026-09-16 | Reranker evaluation | Completed the four-retriever comparison. | Reranker underperformed Hybrid RRF, so it remains an experimental branch. |
| 2026-09-16 | Baseline RAG | Added a conventional Hybrid-RRF-to-LLM legal-information baseline using the OpenAI Responses API. | Context, abstention, citation traceability, API-key handling, and orchestration tests pass. |
| 2026-09-19 | Baseline RAG provider | Switched the fixed baseline LLM provider to Groq using its OpenAI-compatible Responses API. | Groq key/base-URL configuration tests pass; retrieval code unchanged. |
| 2026-09-24 | Phase 9 query/case analysis | Added deterministic query kind/complexity signals, versioned structured output, and opt-in Groq span extraction; baseline behavior remains unchanged. | Four Phase 9 unit tests pass; seven representative offline CLI cases inspected. |
| 2026-09-24 | Phase 9 classification refinement | Distinguished procedural and out-of-scope queries; multi-issue classification now requires multiple questions or joined legal issue types. | Phase 9 unit tests and all seven documented CLI scenarios pass on Python 3.13. |
| 2026-09-24 | Phase 10 reasoning planner | Added deterministic, versioned reasoning plans for offence, punishment, exception/defence, procedural, provision lookup, and general legal-rule retrieval. | Planner tests pass for legal query shapes, dependencies, and out-of-scope queries. |
| 2026-09-24 | Phase 10 step-level retrieval | Added independent Hybrid RRF retrieval per plan step with full evidence provenance and a JSON CLI; Phase 8 baseline path unchanged. | Ten Phase 10 tests pass; full CLI retrieved five records per step with `top_k=5`, `candidate_k=20` using the local model cache in offline mode. |
| 2026-09-24 | Phase 11 evidence sufficiency | Added deterministic per-step `SUPPORTED`, `PARTIALLY_SUPPORTED`, `UNSUPPORTED`, and `UNCERTAIN` assessments, matched/missing requirement types, and auditable reason codes. | 24 combined Phase 9?11 tests pass; malformed, ambiguous, conflicting, empty, partial, and high-score unsupported cases covered. |
| 2026-09-24 | Versioned Penal Code label correction | Fixed parsing for unnumbered Exception 1 after section 300 and the leading-dot `.301.` label; preserved raw records, positions, and chunk IDs. Rebuilt v2 processed JSON/BM25 artifacts and cloned the dense baseline into a separate v2 database, updating only citation metadata because all three corrected records have unchanged embedding text. | Positions 341-344 map to 300, 300 (Exception 1), 301, 302; v2 indexes contain 35,630 non-empty records. |
| 2026-09-25 | Phase 12 next-action policy | Added a pure deterministic policy mapping per-step Phase 11 assessments and bounded execution state to continue, retrieve more, clarify, acknowledge uncertainty, or stop. Clarification requires explicitly identified missing user facts. | 12 policy tests pass; the Phase 9-12 targeted suite passes. |
| 2026-09-26 | Phase 13 clarification and uncertainty handling | Added deterministic clarification question construction, bounded evidence-based uncertainty acknowledgements, and immutable versioned execution state. Phase 12 remains the sole action selector; no end-to-end loop or LLM phrasing was added. | 16 Phase 13 tests and 52 combined Phase 9-13 tests pass. |
| 2026-09-26 | Phase 14 adaptive reasoning orchestration | Connected analysis, planning, per-step retrieval, sufficiency, next-action policy, clarification, uncertainty, bounded retries, dependency order, resumable state, and terminal-only optional answer generation. | Nine orchestrator integration tests and 61 combined Phase 9-14 tests pass. |
| 2026-10-11 | Phase 15 adaptive reasoning benchmark construction | Added a 55-query pilot with reasoning steps/dependencies, corpus-linked provisions, sufficiency, clarification, uncertainty, support labels, provenance, and per-item review status. Added annotation guidelines, a dataset card, and a validating loader. Existing 36-query retrieval benchmark left unchanged. | Benchmark loader verifies schema, annotation consistency, and citation metadata against the v2 corpus; focused validation tests pass. Independent legal-domain review remains pending. |
| 2026-10-11 | Phase 15 pilot freeze and Phase 16 evaluator | Validator errors now include query IDs and field paths; added a frozen validation report with category counts and SHA-256 hashes. Added a same-query Phase 8/14 evidence and deterministic-outcome comparison runner. | Ten benchmark/comparison unit tests pass. Initial 55-query comparison completed with local indexes and no answer-generation API. |
| 2026-10-11 | Phase 16 evaluator audit and Phase 14 failure debugging | Split initial retrieval, per-step retrieval, final evidence coverage, retrieval cost, outcome labels, and failure-stage reporting. Fixed direct legal lookup planning, procedural/contract query classification, narrow provision sufficiency matches, and explicit missing-fact action priority. Clarification cases depending on external fact annotations are flagged as unobservable when those facts are not supplied. | Corrected 55-query comparison completed as version 1.1 on benchmark 1.0.1; focused regression/evaluator tests pass. Historical comparison remains unchanged. Independent legal review remains pending. |
| 2026-12-18 | Phase 17A environment and baseline verification | Repaired the local Python environment and audited saved comparison metrics. | 105 pins match, pip check clean, 103 tests passed, 140 hashes unchanged. |
| 2026-12-18 | Phase 17B failure analysis | Exported frozen traces, reconciled outcomes and documented attribution limits. | 103 original and eight analysis tests passed. All 140 protected hashes matched. |
| 2026-12-18 | Phase 17C alignment sensitivity | Prepared a two-stage review package and compared frozen scoring rules. | 111 prior and eight new tests passed. All 140 protected hashes matched. |
| 2026-12-18 | Phase 17D review infrastructure | Added two-stage intake, agreement, adjudication, versioned mapping and separate calibration tools. Documented metadata findings and experiment designs. | 119 prior and 13 new tests passed. All 140 protected files and 30 prior report artifacts matched. |
| 2026-12-18 | Phase 18A repeated objectives | Ran 55 fresh control and 55 experimental executions offline. Preserved the default planner. | 132 prior and 11 new tests passed. All 140 protected hashes matched. Original scorer verified both exact results. |
| 2026-12-18 | Phase 18B evidence attribution | Replayed two planners with native and selective assignment at fixed retrieval volume and attachment count. | 143 prior and 13 new tests passed. All 140 protected and 57 previous artifact hashes matched. |
| 2026-12-18 | Phase 18C evidence sufficiency | Reconstructed 152 assessments and ran 220 fresh executions. Retain original checker. | 156 prior and 12 new tests passed. Verified 140 baseline and 72 earlier artifact hashes. |
| 2026-12-19 | [Phase 18C.1](reports/phase18c1/REPORT.md) | Isolated general-rule pathway tested in 110 fresh executions. Excluded on fixed agreement. | [Checkpoint](reports/phase20d/checks/18c1.log) |
| 2026-12-19 | [Phase 18D](reports/phase18d/REPORT.md) | Bounded retries saved candidates but lost pooled recall. Matched static searches completed. | [Checkpoint](reports/phase20d/checks/18d.log) |
| 2026-12-19 | [Phase 18E](reports/phase18e/REPORT.md) | All six clarification cases detected with one extra. Scripted continuation only. | [Checkpoint](reports/phase20d/checks/18e.log) |
| 2026-12-19 | [Phase 18F](reports/phase18f/REPORT.md) | Terminal dual-rank safeguard excluded after three fewer raw matches. | [Checkpoint](reports/phase20d/checks/18f.log) |
| 2026-12-19 | [Phase 18G](reports/phase18g/REPORT.md) | Native repeated-objective candidate selected for research only. | [Checkpoint](reports/phase20d/checks/18g.log) |
| 2026-12-19 | [Phase 18H](reports/phase18h/REPORT.md) | Ablations and equal-volume comparisons completed on development questions. | [Checkpoint](reports/phase20d/checks/18h.log) |
| 2026-12-19 | [Phase 19A](reports/phase19a/REPORT.md) | Common format, reference checks and rubric implemented. | [Checkpoint](reports/phase20d/checks/19a.log) |
| 2026-12-19 | [Phase 19B](reports/phase19b/REPORT.md) | Confirmed-free hosted generation and technical review. See the snapshot for exclusions. | [Checkpoint](reports/phase20d/checks/19b.log) |
| 2026-12-19 | [Phase 20A](reports/phase20a/REPORT.md) | Candidate masking and release adapter ready. No independent submissions. | [Checkpoint](reports/phase20d/checks/20a.log) |
| 2026-12-19 | [Phase 20B](reports/phase20b/REPORT.md) | Power sensitivity and independent custody checks ready. No held-out data obtained. | [Checkpoint](reports/phase20d/checks/20b.log) |
| 2026-12-19 | [Phase 20C](reports/phase20c/REPORT.md) | Proposed protocol and freeze gate ready. Confirmation blocked. | [Checkpoint](reports/phase20d/checks/20c.log) |
| 2026-12-19 | [Phase 20D](reports/phase20d/REPORT.md) | Paired estimates, dependence sensitivity and cumulative regression audit. | [Checkpoint](reports/phase20d/checks/20d.log) |
| 2026-12-19 | [Phase 20E](reports/phase20e/REPORT.md) | Technical package and readiness record. Independent legal and confirmatory evidence pending. | [Checkpoint](reports/phase20d/checks/20e.log) |
| 2026-12-19 | [Phase 19C](reports/phase19c/REPORT.md) | Audited all prior hosted responses and isolated a schema and citation repair. Hosted pilot blocked by free capacity. | 201 existing and 16 additional tests passed. |
| 2026-12-19 | [Evaluation resume](reports/resume19c/REPORT.md) | Earlier quota preflight and independent review preparation. | 217 existing and three coordinator tests passed. |
| 2026-12-19 | [Hosted 19C.1](reports/hosted19c/REPORT.md) | Strict validation failed on 13/16 assignments. All 220 full-study slots remain unattempted. | 220 tests passed and 16 outputs per blinded packet verified. |

## Current project artifacts

The [Phase 17A report and proposed Phase 17B plan](reports/phase17a/REPORT.md) link to the audit, test log and pre-repair manifest.

| Artifact | Purpose | Status |
| --- | --- | --- |
| `data/raw/Contextualized_Bangladesh_Legal_Acts.json` | Original contextualized legal-acts dataset. | Present; unchanged. |
| `data/raw/acts/` | 1,484 individual raw act JSON files. | Present; unchanged. |
| `data/processed/legal_sections.json` | Section-level retrieval documents with preserved legal metadata and provenance. | Generated; 35,633 records. |
| `src/ingestion/preprocess.py` | Converts the source dataset into retrieval units. | Implemented and validated. |
| `src/retrieval/bm25.py` | Builds, persists, loads, and queries the lexical BM25 index. | Implemented and validated. |
| `src/retrieval/dense.py` | Builds and queries semantic legal retrieval with Chroma. | Implemented, unit-tested, and fully indexed. |
| `src/retrieval/hybrid.py` | Fuses BM25 and dense candidates with Reciprocal Rank Fusion. | Implemented and validated. |
| `src/retrieval/reranker.py` | Reranks hybrid candidates with a cross-encoder while preserving citations. | Implemented and tested; benchmark comparison complete. |
| `src/rag/context.py` | Builds structured, bounded evidence blocks from retrieved sections. | Implemented and tested. |
| `src/rag/prompt.py` | Defines the evidence-only legal-information prompt. | Implemented. |
| `src/rag/llm.py` | Fixed-model Groq Responses API adapter using the OpenAI client. | Implemented; uses `openai/gpt-oss-120b` by default. |
| `src/rag/baseline.py` | Conventional Hybrid-RRF baseline answer generation with traceable citations. | Implemented and tested. |
| `src/analysis/schemas.py` | Versioned query-analysis types and exact-source span validation. | Implemented and verified. |
| `src/analysis/rules.py` | Auditable deterministic query-shape signals and initial type/complexity classification. | Implemented and verified. |
| `src/analysis/query_analyzer.py` | Offline-first analysis API and CLI with optional validated LLM assistance. | Implemented and verified. |
| `tests/test_query_analyzer.py` | Phase 9 category, schema, span, and LLM fallback coverage. | Four tests pass. |
| `src/reasoning/schemas.py` | Versioned reasoning plan/step schemas, dependencies, status, and attached provenance-rich evidence. | Implemented and verified. |
| `src/reasoning/planner.py` | Deterministic plan generation from Phase 9 analysis and explicit issue cues. | Implemented and verified. |
| `src/reasoning/step_retriever.py` | Separate Hybrid RRF call per step with preserved candidate settings and evidence records. | Implemented and verified. |
| `src/reasoning/cli.py` | JSON plan/retrieval CLI; supports plan-only inspection. | Implemented and verified. |
| `src/reasoning/evidence_rules.py` | Deterministic requirement rules by reasoning-step type. | Implemented and verified. |
| `src/reasoning/sufficiency.py` | Independent evidence-attached step assessments with explicit uncertainty and reason codes. | Implemented and verified; no retrieval or LLM calls. |
| `src/reasoning/next_action.py` | Versioned deterministic next-action decision and validated retry/clarification state. | Implemented and verified; pure policy with no retrieval or LLM calls. |
| `src/reasoning/clarification.py` | Bounded neutral clarification requests from explicit Phase 12 targets. | Implemented and verified; does not infer missing facts or call an LLM. |
| `src/reasoning/uncertainty.py` | Bounded structured uncertainty response with relevant quoted passages and missing information. | Implemented and verified; does not make a legal conclusion. |
| `src/reasoning/execution_state.py` | Versioned state for query, plan, active step, bounded attempts, user facts, assessments, and action history. | Implemented and verified; immutable updates and JSON serialization. |
| `src/reasoning/orchestrator.py` | Bounded end-to-end reasoning loop with clarification pause/resume, uncertainty terminal handling, and optional final LLM generation. | Implemented and verified with injectable retrieval/LLM interfaces. |
| `tests/test_orchestrator.py` | Multi-step, retrieval budget, clarification/resume, uncertainty, and terminal-generation orchestration coverage. | Eight tests pass. |
| `data/benchmark/reasoning_queries.json` | Pilot benchmark for adaptive legal reasoning behavior. | 55 annotated scenarios; corpus references structurally checked; independent legal review pending. |
| `data/benchmark/reasoning/annotation_guidelines.md`, `dataset_card.md` | Annotation protocol, dataset provenance, intended use, and limitations. | Added; review workflow and pending validation status documented. |
| `src/evaluation/reasoning_benchmark.py` | Loads and validates the reasoning benchmark, decision labels, dependencies, and corpus references. | Implemented; CLI reports corpus match and review state. |
| `tests/test_reasoning_benchmark.py` | Pilot size/categories, schema, unique IDs, dependencies, annotation consistency, and corpus provenance coverage. | Focused tests pass. |
| `data/benchmark/reasoning/validation_report.json` | Frozen Phase 15 structural/source validation summary and input hashes. | Generated by the benchmark validator; qualified legal review remains pending. |
| `src/evaluation/reasoning_comparison.py` | Runs matched Phase 8 retrieval and Phase 14 orchestration; scores evidence and deterministic outcome labels. | Implemented; results are limited to the measures in the report. |
| `tests/test_reasoning_comparison.py` | Evidence metric and comparison report checks. | Passing. |
| `data/benchmark/reasoning/results/phase16_comparison.json` | Historical Phase 16 comparison using the original pooled/truncated evidence metric. | Preserved unchanged for audit; superseded methodologically by the corrected report. |
| `data/benchmark/reasoning/results/phase16_comparison_corrected.json` | Corrected Phase 16 comparison, per-query traces, and failure analysis. | Complete: 55 matched queries; separate initial, per-step, final-coverage, cost, and outcome metrics; legal review pending. |
| `tests/test_clarification.py`, `tests/test_uncertainty.py`, `tests/test_execution_state.py` | Phase 13 request, uncertainty, bounded-state, and serialization coverage. | 16 tests pass. |
| `tests/test_next_action.py` | Supported, partial, unsupported, uncertain, budget, clarification, stop, validation, and serialization policy coverage. | Ten tests pass. |
| `data/processed/legal_sections_v2.json` | Corrected section labels with stable source positions and chunk IDs. | Generated; 35,633 valid records. |
| `data/processed/bm25_index_v2.pkl` | BM25 index built from corrected processed records. | Generated; 35,630 non-empty records indexed. |
| `chroma_db_v2/` | Versioned dense index cloned from the baseline with corrected citation metadata. | Complete; 35,630 records. Embeddings are unchanged because retrieval text is unchanged. |
| `tests/test_evidence_sufficiency.py`, `tests/test_preprocess.py` | Phase 11 sufficiency and section-label regression coverage. | Passing. |
| `tests/test_reasoning_planner.py` | Phase 10 query-shape planning and dependency tests. | Six tests pass. |
| `tests/test_step_retrieval.py` | Per-step search, candidate-setting, status, and provenance tests. | Four tests pass. |
| `chroma_db/` | Persistent Chroma database for dense legal vectors. | Complete; 35,630 sections indexed. |
| `data/model_cache/` | Project-local cache of the BGE embedding model. | Downloaded; ignored by Git. |
| `data/processed/bm25_index.pkl` | Persistent BM25 index and citation metadata. | Generated; 35,630 non-empty sections indexed. |
| `tests/test_bm25.py` | BM25 tokenizer, persistence, and ranking tests. | Passing. |
| `tests/test_dense.py` | Dense-index persistence and semantic ranking tests. | Passing. |
| `tests/test_hybrid.py` | RRF fusion, duplicate merging, source preservation, and limit tests. | Passing. |
| `tests/test_reranker.py` | Reranker scoring, ranking, metadata, limits, and tie behavior. | Passing. |
| `tests/test_baseline_rag.py` | Context, citations, abstention, configuration, and baseline orchestration tests. | Passing. |
| `data/benchmark/retrieval_queries.json` | Versioned, manually mapped legal retrieval benchmark. | 36 validated queries. |
| `src/evaluation/retrieval_eval.py` | Runs retrieval experiments and exports Recall@5, Recall@10, and MRR. | Implemented and validated. |
| `data/benchmark/results/` | Reproducible per-query and aggregate evaluation artifacts. | Generated. |
| `tests/test_retrieval_eval.py` | Metric calculation and result-export tests. | Passing. |
| `requirements.txt` | Pinned installed Python dependencies. | Present. |
| `.env.example` | Placeholder for future provider configuration. | Present. |

## Processed-record design

Each processed record contains:

- A unique `chunk_id` based on source act and section position.
- Act metadata: title, number, year, language, repeal status, and source URL.
- Legal content: section text, section identifier, section position, and footnotes.
- Provenance/context: source file, government context, and legal-system context.

The source act number cannot serve as a unique identifier because it may be reused. The processed `chunk_id` therefore uses the source file plus the section's position within that act.

## Verification summary

Phase 17A verified the existing packages with Python 3.13.5 and reproduced all saved comparison aggregates from frozen traces. Independent review and fresh retrieval replication remain outstanding.

- 2026-09-20 retrieval ablation completed: 48 configurations on the unchanged 36 queries plus one excluded diagnostic. Added `src/evaluation/retrieval_ablation.py`, three passing tests, and a README command. Results, raw ranks and run manifest are in `data/benchmark/ablations/2026-09-20/`; see `REPORT.md` for all single-factor comparisons and limitations. Production defaults remain unchanged.
- Ablation control reproduced Hybrid RRF Recall@5 0.833333, Recall@10 0.916667, MRR@10 0.672718. Pool 100 alone yielded 0.861111 / 0.972222 / 0.680556. Best grid MRR@10 was 0.692008 (pool 100, RRF 60, weights 0.8/1.2); highest Recall@5 was 0.888889. Treat this benchmark as development data after tuning; validate on independent queries before promoting a setting.

- 2026-09-20 diagnostic: for `What punishment applies for murder?`, the exact Hybrid CLI and baseline (`top_k=5`, `candidate_k=20`) both returned chunk suffixes 0351, 0125, 0040, 0342, 0118. A temporary print immediately after baseline retrieval records the ranks and scores. No retrieval logic or indexes were changed.
- Penal Code section 302 (`act_act-print-11_section_0344`) ranks 7 with the baseline candidate pool: dense rank 2, absent from BM25 top 20, RRF 0.01612903. The earlier reported hybrid rank 3 used `candidate_k=100`, so it did not describe the baseline. The live baseline completed and reported insufficient evidence.
- Provenance review of raw `act-print-11.json`: array item 342 contains an unnumbered “Exception 1” continuance immediately after item 341, whose text begins with section 300. `preprocess.section_identifier()` falls back to the array position when no leading number matches, so it labels that exception “342”; this is a raw-record boundary/numbering gap combined with a position-as-section fallback. Item 343 begins `.301.`, which also fails the current leading-number pattern and is liable to become label “343”. No source data or processed index was changed. Review/repair label mapping before relying on these citations.
- Phase 10 CLI smoke retrieval for “What punishment applies for murder?” produced independent offence and punishment searches (five evidence records each); the per-step result lists and full provenance remain separate. No answer or evidence-sufficiency decision is produced.
- Combined Phase 9/10 suite: 14 tests pass (`tests.test_query_analyzer`, `tests.test_reasoning_planner`, `tests.test_step_retrieval`).

- `src` compiles successfully.
- Preprocessor command executes successfully against the real dataset.
- Processed record count: **35,633**.
- `chunk_id` uniqueness: **validated**.
- Raw dataset remains readable after preprocessing.
- BM25 unit tests pass (tokenization, index persistence, and relevance ranking).
- The targeted query `Section 302 punishment for murder` returns Penal Code section 302 as the top result.
- Dense retrieval unit test passes using a deterministic local embedding model.
- The production BGE model loads successfully and returns 384-dimensional vectors.
- Chroma contains all **35,630** non-empty legal sections.
- Hybrid RRF tests pass: common documents are boosted, duplicates merge, source-only results remain, and limits are enforced.
- The end-to-end hybrid CLI returns fused legal evidence with retriever ranks and scores.
- Cross-encoder unit tests pass; each reranked result retains chunk ID, statute metadata, source URL, RRF score, and `reranker_score`.
- Baseline RAG tests pass and the OpenAI-compatible Python SDK is pinned in `requirements.txt`.
- Baseline API requests use `GROQ_API_KEY` and `https://api.groq.com/openai/v1` without affecting retrieval.
- The baseline uses Hybrid RRF by default; reranking is explicitly opt-in for experimentation.
- Evaluation benchmark contains 36 manually assigned, source-validated relevant section IDs.
- All nine retrieval and evaluation tests pass.

## Retrieval evaluation results

## Phase 16 adaptive reasoning comparison

The original `phase16_comparison.json` is preserved as a historical run. Its pooled
adaptive evidence was truncated to five records, which did not compare like-for-like
with the baseline. The corrected run is
`data/benchmark/reasoning/results/phase16_comparison_corrected.json` (comparison
version 1.1, benchmark version 1.0.1-pilot). It keeps distinct measures rather
than combining first-call, multi-step, and post-retry evidence.

Initial retrieval compares the Phase 8 query-level top five with the first
retrieval call made by Phase 14. Evidence averages include the 52 queries with
gold evidence. Final coverage is the union of all final evidence attached to
adaptive steps after retries, with no top-five truncation. Per-step metrics
match expected and system steps by issue type and occurrence order; this is an
approximation, not semantic equivalence.

| Measure | Phase 8 baseline | Phase 14 adaptive |
| --- | ---: | ---: |
| Initial mean Recall@5 | 0.759615 | 0.785256 |
| Initial mean Precision@5 | 0.176923 | 0.180769 |
| Initial Hit@5 | 0.807692 | 0.865385 |
| Retrieval calls | 55 | 74 |
| Returned records | 275 | 465 |

Adaptive final evidence coverage over 52 evidence-evaluable queries is mean
Recall 0.801282, mean Precision 0.165865, and Hit 0.865385. Across 62 gold-bearing
expected steps (39 matched and 23 unmatched scored as zero), mean first-call
Recall@5 is 0.413978 and final step recall is 0.430108. Summing per-query
unique record counts gives 337 for adaptive retrieval
(6.127 unique records per query on average), compared with 275 for the baseline.
These figures answer different questions and should not be collapsed into one
comparison score.

Raw outcome-label accuracy against annotations is 0.781818. Evidence-conditioned
outcome accuracy is 0.472727 (0.530612 on the information-comparable subset).
Conditioning changes `answer` to `uncertainty` if any gold-bearing expected
step lacks a final hit on that step, including unmatched steps. Six clarification cases depend on externally annotated missing
facts that were not supplied to the system; those cases are marked
unobservable for evaluating the system's current fact-detection behavior. The
failure report groups all queries by expected/predicted outcome, category, and
failure stage. Phase 8 answer quality is not scored, and none of these pilot
metrics establish comparative legal reasoning quality.

The benchmark has not received independent legal-domain review and is neither
held out nor statistically powered. Treat the results as development diagnostics,
not legal-correctness claims.
| Retriever | Recall@5 | Recall@10 | MRR |
| --- | ---: | ---: | ---: |
| BM25 | 0.694444 | 0.833333 | 0.541545 |
| Dense | 0.750000 | 0.888889 | 0.592626 |
| Hybrid RRF | **0.833333** | **0.916667** | **0.672718** |
| Cross-encoder reranker | 0.750000 | 0.833333 | 0.609369 |

These results are from the initial 36-query benchmark. Hybrid RRF is the strongest configuration and is therefore the baseline RAG retriever. The reranker remains available for experiments but is not part of the default baseline. The benchmark should be expanded and independently reviewed before treating the figures as final thesis results.

## Phase 17B technical findings

Of 62 expected steps, 28 had an own-step hit, 20 had annotated evidence elsewhere and 14 had no hit on any call. Of the 23 unmatched steps, 19 had evidence elsewhere. Only 10 of the 14 absent cases had a matching system step. Mean final recall was 43.01% across expected steps and 68.38% on the selected 39 matched steps. Neither comparison establishes semantic equivalence.

The [outcome analysis](reports/phase17b/OUTCOMES.md) reconciles 43/55 raw, 26/55 conditioned and 26/49 comparable decisions. Of 22 answers against conditioned uncertainty, 20 followed a target switch and two were originally uncertain. One conditioned answer ended uncertain, and six external clarification cases were analyzed separately. Eight matched misses were assessed supported. These are trace observations with incomplete gold labels possible and no independent assessment of answer quality.

Run `python reports/phase17b/analyze.py` in the repaired environment to verify the frozen inputs and reproduce the [exports](reports/phase17b/export/summary.json) in memory.

## Phase 17C provisional results

The [comparison table](reports/phase17c/export/metrics.csv) preserves the exact control of 39/62 aligned steps, 43.01% mean final recall and 26/55 conditioned correct. Compatible type matching yielded 51/62, 59.68% and 35/55. A separate explicit wording proxy yielded 45/62, 52.69% and 32/55. Pooling yielded 48/62 hits, 75.00% recall and 40/55 conditioned correct without assigning steps. Predictions stayed fixed. These retrospective scores quantify evaluation sensitivity and cannot establish better legal reasoning. Independent semantic results remain unavailable.

The [review protocol](reports/phase17c/REVIEW.md) separates objective matching from inspection of 274 sections. Two section labels differ between corpus snapshots. Both versions are included for expert review. Run `python reports/phase17c/evaluate.py` in the repaired environment to verify the protected inputs and all eight exports.

## Phase 17D technical preparation

The [review workflow](reports/phase17d/WORKFLOW.md) uses the original blank forms. All eight Phase 17C exports reproduced byte for byte. Original machine mapping replay retained 26/55 conditioned and 26/49 comparable decisions. No independent agreement or rescoring result exists. Real submission and release validation remain pending.

The [metadata investigation](reports/phase17d/CORPUS.md) found that chunk 0342 contains section 300 Exceptions 1–5 and chunk 0343 corresponds to section 301. No corpus, index or annotation was changed. The [held-out protocol](reports/phase17d/HELD_OUT.md) and [experiment plan](reports/phase17d/EXPERIMENTS.md) are proposals only.

## Phase 18A exploratory planner results

The [isolated planner and run design](reports/phase18a/DESIGN.md) changed four plans. The [fresh results](reports/phase18a/fresh/summary.json) show 60 to 64 planned steps, 60 to 62 executed steps, 39 to 45 exact matches and 51 to 57 provisionally compatible matches. Exact final step recall rose from 43.01% to 52.69% and final query recall from 80.13% to 82.24%. Calls increased from 74 to 78. The total retrieval budget varied.

Only q043 changed decision. Its first general-rule assessment path terminated uncertain before two later objectives could run. Exact conditioned agreement rose from 26/55 to 27/55 while raw agreement fell from 43/55 to 42/55. These are development diagnostics. Do not integrate the experimental planner on this evidence.

## Phase 18B exploratory attribution results

The [isolated allocator](reports/phase18b/attribute.py) recovered one additional Phase 14 step hit (q051) and none under Phase 18A. Exact step recall rose from 43.01% to 44.62% under Phase 14 and stayed at 52.69% under Phase 18A. Three other transfers per planner lacked target annotation overlap. Complete query coverage and decision agreement stayed unchanged on frozen paths. No live execution effects were measured.

The [20-case reconciliation](reports/phase18b/results/prior20.csv) found no exact Phase 14 recipient for 19 earlier misses. Under Phase 18A, four already had hits and 16 lacked a recipient. Pooling future or unassigned evidence is diagnostic only. Keep native attribution and the q043 sufficiency limitation unchanged. Run `python reports/phase18b/replay.py` to verify the deterministic exports.

## Deferred work

- Independent review of the Phase 15 pilot, held-out evaluation and legal answer assessment remain outstanding. The 19C.1 full run is blocked by technical acceptance failure.

## Phase 18C exploratory sufficiency results

The [experimental checker](reports/phase18c/checker.py) allowed Phase 18A q043 to progress through all three objectives. On fixed evidence, exact supported misses stayed at 8/11 and 6/9 for Phase 14 and 18A respectively. Withheld hits rose from 1/28 to 5/28 and 2/34 to 5/34. These comparisons use annotation overlap as a proxy. Factual sufficiency remains unassessed.

Fresh execution used five additional calls per planner. Raw outcome agreement fell from 43/55 and 42/55 to 40/55 each. Exact conditioned agreement rose by one case each with recomputed targets but fell to 25/55 each with original targets held fixed. See the [paired changes](reports/phase18c/stage_b/changes.csv) and [verification log](reports/phase18c/verification.log).

## Research handoff

Keep 19B, 19C.1 and 19C.2 separate. Follow the [human validation guide](reports/final_handover/HUMAN_VALIDATION_GUIDE.md) for independent reviews and custody. Both full 19C schedules remain unattempted. No manuscript or Phase 21 work has begun.

## Update rule

Whenever implementation work is performed, add a dated entry to **Completed work** and update the affected artifact, verification, deferred-work, and next-task sections as needed.
