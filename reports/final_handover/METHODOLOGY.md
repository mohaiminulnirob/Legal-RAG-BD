# Methods and measurement

## Data lineage

[Ingestion](../../src/ingestion/preprocess.py) normalizes data/raw/Contextualized_Bangladesh_Legal_Acts.json into data/processed/legal_sections.json. The 1,484 acts yielded 35,633 distinct section records. Source file and within-act position form the chunk ID because act numbers can recur. Records retain title, number, year, language, repeal metadata, URL, text, identifier, position, footnotes and context. Three empty records were excluded from both indexes. Identity is stable within the snapshot. Neither the positional suffix nor a populated repeal field certifies a legal pinpoint or current effect.

The [36 retrieval prompts](../../data/benchmark/retrieval_queries.json) span criminal, contract, evidence and procedural law. The [reasoning pilot](../../data/benchmark/reasoning/dataset_card.md) v1.0.1 contains 21 lookups, nine evidence retrieval, six procedural, five multi-step, three ambiguous, three scope, two insufficient-evidence, two missing-facts and four other cases. These are category counts. The six clarification **outcomes** cut across categories. Both English sets informed development. No population sampling weights or independent gold review exist.

## Component map

Paths below are relative to [src](../../src/) unless linked. The [register](EXPERIMENT_REGISTER.md) gives the paired results and disposition.

|Purpose and implementation|Operational method|Evidence and boundary|
|---|---|---|
|Exact terms and numbers · retrieval/bm25.py|Lowercase English tokenization preserves section numbers and contractions. Persist BM25 in data/processed/bm25_index.pkl.|Strong for explicit identifiers. Lowest initial top-five recall.|
|Paraphrases · retrieval/dense.py|BAAI/bge-small-en-v1.5, normalized 384-dimensional vectors, Chroma cosine index in chroma_db.|Improved recall over lexical alone. No Bangla validity study.|
|Complementarity · retrieval/hybrid.py|Merge by chunk ID. Sum branch weights divided by 60 plus each one-based rank, one term per available branch. Equal weights and 20 candidates per branch initially. Retain ranks and scores.|Best initial comparison. Fusion is a rank heuristic.|
|Pairwise relevance · retrieval/reranker.py|Score the hybrid top 20 with cross-encoder/ms-marco-MiniLM-L-6-v2.|Top-five recall regressed. Extra CPU work excluded.|
|Single-pass reference · rag/baseline.py, context.py, prompt.py, llm.py|Format ranked excerpts and citation metadata, limit response to context and support abstention. The historical provider moved to Groq.|Top five reproduced on all 55. No native plan or action score. Common generation adapters differ from this prompt.|
|Identify scope · analysis/query_analyzer.py, rules.py, schemas.py|Classify kind, complexity and issue cues deterministically. Optional hosted extraction is outside the native comparison.|Smoke and unit coverage. Wording-sensitive, no calibrated classification accuracy.|
|Decompose · reasoning/planner.py, step_retriever.py|Create ordered IDs, types, dependencies, requirements and focused searches for offence, punishment, defence, procedure, provision or general rule.|Original plans align only 39/62. Multiple tasks can share a type.|
|Retain distinct facets · [18A](../phase18a/experimental.py)|Only one eligible family may expand. Separate agreement facets, investigator statements and discovery, or arrest and continued custody. Competing or unsupported triggers fall back. Use query analysis alone.|45/62 aligned. The intervention changes count, wording, order and requirements jointly.|
|Attribute and check · reasoning/orchestrator.py, evidence_rules.py, sufficiency.py|Merge unique IDs within the active step. Record matched and missing requirements, positive records and reasons for supported, partial, unsupported or uncertain states.|Score alone cannot prove support. Statutory text can pass on body and label. Generic rule cues have no positive path.|
|Bound action · reasoning/execution_state.py, next_action.py, clarification.py, uncertainty.py|Maintain attempts, pending facts, evidence and history. Separate missing user facts from retrievable document gaps. Resume only on matching context.|Explicit facts must be supplied. Early termination can leave later objectives untouched.|
|Answer custody · [19A](../phase19a/answers.py) and [19B](../phase19b/README.md)|Conventional top five, adaptive latest positive IDs or source-free memory. Use compact excerpts up to 4,000 characters, question and control. Preserve raw output and shared requests.|Unequal citation burden. See [generation versions](ARCHITECTURE.md) for why strict acceptance cannot establish quality.|

## Scoring rules

Use [retrieval_eval.py](../../src/evaluation/retrieval_eval.py) for the 36 and the [corrected comparison](../../data/benchmark/reasoning/results/phase16_comparison_corrected.json) with [reasoning_comparison.py](../../src/evaluation/reasoning_comparison.py) for the 55. Keep the earlier Phase 16 file historical. Recall at a cutoff measures the fraction of annotated IDs found. Reciprocal rank uses the first relevant position, zero on a miss. The sweep explicitly truncates at ten.

For each of 52 evidence-bearing queries or 62 expected evidence-bearing objectives, let G be distinct annotated IDs and R the distinct retrieved IDs in scope. Recall is |G ∩ R| / |G|, precision is |G ∩ R| / |R|, and a hit is any intersection. Empty retrieval scores zero. Average across eligible units. First-call precision uses a fixed denominator of five. Query pooling unions final attachments. Own-step credit requires alignment and execution. All-hit means at least one hit on every expected step in a question. Recovering every ID is stricter.

Exact pairing uses issue type and occurrence. Compatible pairing locks exact links, then allows an unambiguous residual general-rule versus offence or statutory-provision pairing. The wording proxy uses explicit objective language. Neither is adjudicated. Never use overlap to decide equivalence. The retrospective pool ignores order and assignment and bounds availability only.

Raw agreement uses the annotated action. Dynamic conditioning converts an expected answer to uncertainty if any expected evidence-bearing step lacks an own hit, including an unpaired objective. Common fixed scoring applies the original planner's conditioned target to all arms under the same alignment. Dynamic labels can reward losing evidence. Fixed labels can penalize its recovery. Retain all 55 for main action scores. Comparable sensitivity excludes six externally dependent cases. Supported misses and withheld hits compare documentary assessment with ID overlap only on reached aligned objectives.

A call is one search. Sum candidate limits **per branch** across all calls. Returned records include repeats, unique counts deduplicate within a question. A hosted assignment is one system–question pair. Identical requests share one receipt within a version. A local construction has no provider completion, tokens or latency. Distinguish attempt, normal completion, parsed output, strict pass, substantive answer and independently adequate answer.
