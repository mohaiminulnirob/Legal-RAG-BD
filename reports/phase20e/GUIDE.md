# Legal-RAG-BD · technical research guide v1

19 December 2026 · local development snapshot · no independent validation

## Research questions and scope

Compare conventional hybrid RAG with bounded adaptive retrieval and the repeated-objective variant. The primary development hypothesis is greater coverage of distinct reasoning objectives. Secondary questions concern the trade between retrieval cost and coverage, sufficiency errors, missing information, action quality and citation grounding. The signed-off primary confirmation endpoint does not yet exist. Each phase has a dated PLAN.md. Experiments share an English development pilot that informed design. No estimates support national representativeness, Bangla performance or comparative novelty.

## Components and execution

![Components](tables/architecture.svg)

The source tree separates ingestion, hybrid retrieval, analysis, reasoning, generation and evaluation. See [configuration](systems.json). Pass an injected hybrid search and embedding model to [execute](../phase18g/system.py). Conventional mode returns five results for the question. The unchanged Phase 8 baseline normally sends those records to its own prompt. Original mode uses the Phase 14 plan. Candidate mode delegates to the bounded [Phase 18A planner](../phase18a/experimental.py), falling back to the original for nonmatching or competing expansions. It isolates repeated issues such as proof and discovery. Step IDs, prerequisites, requirements, objectives and search queries are generated without benchmark labels.

BM25 and dense BGE results are fused with reciprocal rank under native defaults. ExecutionState records progress, attempts, evidence, unresolved facts and decisions. Native merges retain unique records per step. The checker validates document structure and required evidence matches. A supported judgment permits continuation. An incompatible general rule can still trigger uncertainty. Retry growth is bounded. Explicitly pending facts can interrupt execution. Resume only on the original context, with matching pending keys. No autonomous detector is selected. Unsupported evidence can terminate the plan before independent objectives are reached.

![Transitions](tables/workflow.svg)

For generation, the offline adapter selects the latest positive IDs, recovers compact corpus text and limits each excerpt to 4000 characters. This common interface differs from native prompts and may render dense-only text differently. Response controls, omissions and source-free diagnostic conditions are documented in [generation custody](../phase19b/README.md). No generated response is approved advice.

## Data and metrics

Use [pilot card](../../data/benchmark/reasoning/dataset_card.md), [annotation guidelines](../../data/benchmark/reasoning/annotation_guidelines.md), [review](../phase17c/REVIEW.md), [adjudication](../phase20a/WORKFLOW.md) and [holdout design](../phase20b/DATASET_CARD.md). Retrieval has 36 questions. The reasoning pilot has 55, including 52 with 62 annotated evidence-bearing steps and three scope controls. Six require clarification and two uncertainty. The original index has 35,630 entries. Two disputed section labels and statutory versions require human review. ID overlap cannot prove legal relevance.

- Macro recall divides distinct matched IDs by distinct annotated IDs for each unit. Precision divides by distinct returned IDs. A hit is any match. Expected steps without alignment or retrieval receive zero. Pooled scores use all unique attached IDs per annotated question. Complete own hits require every expected step to have at least one. Initial top-five precision uses denominator five.
- Exact matching uses issue type and occurrence. Provisional compatible matching uses the frozen Phase 17C compatibility procedure. Independent mappings require a separate sealed release. Planning completeness means every expected objective is aligned. Reached counts distinct step calls. Continued counts successful next actions. A supported miss or withheld hit is an annotation proxy on reached aligned steps only.
- Raw agreement uses all 55 annotated actions. Dynamic agreement changes an expected answer to uncertainty if any evidence-bearing step misses. Common fixed agreement applies the original Phase 14 dynamic label to every arm for a given alignment. Dynamic accuracy can rise after a lost hit. A common target may penalize real evidence improvements. Comparable accuracy excludes the six externally dependent cases. The primary accuracy tables retain all six.
- Candidate volume sums candidate_k per branch, including retries. Unique records sum within-query distinct counts. Static times sum search durations. Prefix times omit nonsearch overhead except planning. Native live times include processing after common warmup. Compare timings descriptively only.
- [Statistics](../phase20d/REPORT.md) preserve question dependence, with shared-evidence sensitivity. Human observations are absent. No p-value claim or held-out inference.

## Reproduction

The original Git base is c4f6a9b67e6f4c0fc097dc9e656677221ace2fba. Local changes are versioned by file digests. Windows 11 build 26300, Intel family 6 model 154, 12 logical processors exposed, two Torch threads for live retrieval. Python 3.13.5, torch 2.14.0, sentence-transformers 6.0.1. See the [run manifest](../phase18c1/live/manifest.json) for definitive versions and BGE snapshot. Existing model and corpus artifacts are required. A clean installation was not independently demonstrated. Start from an authorized local copy, using the existing venv where possible.

```powershell
# Fresh environment only
py -3.13 -m venv .venv
$py = '.\.venv\Scripts\python.exe'
& $py -m pip install -r requirements.txt
& $py -m pip check
# Saved-result verification, without generation
& $py -B reports/phase20e/package.py verify
& $py -B reports/phase18c1/score.py
& $py -B reports/phase18d/corrected.py
& $py -B reports/phase18e/screen.py
& $py -B reports/phase18e/interactions.py
& $py -B reports/phase18f/gate.py
& $py -B reports/phase18g/system.py
& $py -B reports/phase18h/ablate.py
& $py -B reports/phase19b/technical.py
& $py -B reports/phase20d/statistics_dev.py
& $py -B reports/phase20d/regress.py .tmp_test/retest 20e
```

Use a unique retest folder. Local scripts compare deterministic exports byte for byte. Fresh timings and hosted outputs need separate runs. Do not replace the archived inputs to compare a replication. Static caches share identical within-query searches. Some stages log wall times separately. Hosted responses use provider defaults apart from the recorded parameters. Only use a confirmed free organization and inspect quotas, permissions and confidential content before any resume. No automatic regeneration. The private archive retains raw model output for auditing. Independent legal assessment precedes dissemination.

## Data rights and distribution

For internal review only. No project redistribution license was found. Retain Bangladesh Legislative and Parliamentary Affairs Division attribution, source URLs and review statutory reuse terms. Check third-party model, service and dependency licenses before any distribution. Do not redistribute raw corpus, model weights, indexes, reviewer information, service identifiers, prompts, private assessments or unverified generated answers. The internal archive remains in the project. The small ZIP is a technical supplement with code, non-sensitive documentation, aggregate tables and dependency pins. It requires the separately controlled base repository and data. Nothing here authorizes public release.

