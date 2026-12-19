# Phase 17B | Systematic failure analysis

18 December 2026 · **Provisional technical findings. Independent Bangladesh legal-domain review is pending.** No interventions, model calls, retrieval reruns or annotation changes.

## What explains the gap?

The adaptive system found at least one annotated chunk for **45 of 52** evidence-bearing queries. Only **28 of 62** expected steps had a hit attached to their matched step. The evaluator asks different questions at these two levels. One hit can satisfy a query even when the system groups issues differently or misses an entire second issue.

Of the 34 steps lacking an own-step hit, **20 had evidence elsewhere in the workflow**, including 19 without an aligned system step. Ten more were aligned but had no annotated hit on any call. Four had neither a match nor a hit. These last four cannot isolate retrieval from the absence of a dedicated plan step. The strongest observed contributor to zero step scores is the matching rule together with the plan structure. How much is legitimate disagreement in issue labels versus missing reasoning remains unknown.

The evaluator changes the expected decision from answer to uncertainty when any evidence-bearing expected step lacks its own hit. The runtime instead assesses the evidence requirements of the steps it actually planned. In 22 cases it completed an answer path against conditioned uncertainty. In 19 of those 22 at least one expected step was unmatched (17 switched targets plus two originally uncertain cases). The policy continued on supported assessments as implemented. There is no trace evidence of a standalone policy branch malfunction.

## Evidence and reproducibility

The [Phase 17A audit](../phase17a/verify.py) verifies all 140 protected hashes and independently recalculates the frozen metrics before [analyze.py](analyze.py) reads [pilot 1.0.1](../../data/benchmark/reasoning_queries.json) and [corrected comparison 1.1](../../data/benchmark/reasoning/results/phase16_comparison_corrected.json). The historical comparison is excluded. All 55 review statuses remain pending. No independent reviewer judgments were available.

| Artifact | Unit and use |
|---|---|
| [Query failure ledger](export/queries.csv) | 55 rows, including agreements. Zero-based trace index into per_query, both targets, decision, findings, evidence, facts and rationale |
| [Expected step alignment](export/steps.csv) | 62 rows. Match on query_id and expected_id. Each rank tuple gives one-based query call, system step, one-based rank and chunk ID |
| [Planned steps](export/plans.csv) | 60 rows, including 21 without an expected match. Final assessment, relevance IDs, missing requirements and decision sequence |
| [Retrieval calls](export/calls.csv) | 74 rows. Ordered chunk IDs, settings, query, one-based within-step attempt and associated decision |
| [Summary and matrices](export/summary.json) | Frozen metrics verified against traces, derived statistics, category breakdown and three confusion matrices |
| [Outcome review](OUTCOMES.md) | All discrepancies, separate external-fact cases, controls and limitations |
| [Proposed experiments](ABLATIONS.md) | Priorities, controls, endpoints and risks. No experiments run |

Join system steps by query_id and system_id to query_id and step_id. A benchmark step_1 and system step_1 need not correspond. Nested CSV values use JSON. Empty system IDs and assessments indicate no alignment. Counts use distinct chunk IDs within each evidence set. Missing IDs refer to annotated chunks only. A relevant alternative may be unannotated.

### Reconciliation and metrics

| Evidence scope | N | Mean recall | Mean precision | Hit rate |
|---|---:|---:|---:|---:|
| Baseline first five | 52 | 75.96% | 17.69% | 42/52 (80.77%) |
| Adaptive first five | 52 | 78.53% | 18.08% | 45/52 (86.54%) |
| Adaptive final query union | 52 | 80.13% | 16.59% | 45/52 (86.54%) |
| Expected step first five | 62 | 41.40% | 9.03% | 27/62 (43.55%) |
| Expected step final | 62 | 43.01% | 8.66% | 28/62 (45.16%) |
| Matched step first five | 39 | 65.81% | 14.36% | 27/39 (69.23%) |
| Matched step final | 39 | 68.38% | 13.76% | 28/39 (71.79%) |

Initial precision divides hits by five, final precision by distinct attached IDs. Recall divides hits by distinct annotated IDs. Hit requires any overlap. Means exclude empty gold. Three scope cases contribute to cost and decision metrics only. Matched-only rows select easier-to-align cases. All-step final recall equals matched mean times 39/62 because the 23 unmatched steps each score zero. This arithmetic isolates the denominator effect without establishing what a different planner would retrieve.

Paired first calls hit on both systems for 41 queries, neither for six, adaptive alone for q004, q008, q038 and q054, baseline alone for q031. Across 55 queries the baseline returned 275 records in 55 calls, adaptive 465 in 74 calls (1.345 per query). Per-query distinct counts sum to 275 and 337 (5.00 and 6.13 per query). Across the full run the counts are 176 and 205. Increased volume is a cost, and final coverage is untruncated.

## Alignment and evidence attribution

| Expected step classification | Own final hit | Elsewhere only | Absent across all calls | Total |
|---|---:|---:|---:|---:|
| Matched by type and occurrence | 28 | 1 | 10 | 39 |
| Issue type absent | 0 | 17 | 4 | 21 |
| Too few occurrences | 0 | 2 | 0 | 2 |
| Total | 28 | 20 | 14 | 62 |

All 20 elsewhere hits survived in the final query union. Across steps, 48/62 have some final union overlap. This is an availability diagnostic only. One chunk can count for multiple expected steps, and presence does not establish correct use. None of the 39 matched steps lacked a call or lost its only hit after retrieval.

### All 23 unmatched steps across 21 queries

The [planner](../../src/reasoning/planner.py) builds at most one step per issue type and emits legal_rule only when other specifications are absent. The [evaluator](../../src/evaluation/reasoning_comparison.py) pairs equal types by occurrence order. A different label alone precludes a match. In this table “elsewhere” means that some system call returned the step's gold, even in a one-step plan.

| Expected → actual plan | Elsewhere | Absent | Interpretation |
|---|---|---|---|
| legal_rule → offence | q004, q007, q014, q020, q046 | q003 | A general label and a specialized plan may describe the same request |
| legal_rule → statutory_provision | q006, q017, q025, q026, q048, q054 | q043 steps 1 and 2 | q043 has two distinct objectives, competency and consent, beyond the matched contract step |
| statutory_provision → offence | q012 | — | Definition request with a gold hit |
| statutory_provision → procedural_rule | q030, q044, q045 step 2 | q045 step 1 | q045 collapses two provision objectives into one procedural call |
| punishment → statutory_provision | q028 | — | Compensation wording and punishment annotation warrant review |
| procedural_rule → offence | q035 | — | Cognizance question includes an offence cue |
| Second procedural_rule → one procedural_rule | q047 step 2 | — | First call retrieved the second objective at rank 2, missing the first |
| Second statutory_provision → procedural_rule plus one statutory_provision | q051 step 2 | — | The sole provision step aligns to the first objective but retrieves the second |

The first six rows describe 21 absent types. The last two are occurrence shortfalls. q043 and q045 each contribute two unmatched steps. The 21 extra system steps are unpaired under this rule. They cannot automatically be called unnecessary.

**Matched misses.** q051 step 1 is the single cross-step case. Its gold appears on the procedural call at rank 5. The provision call returns the second objective's gold at rank 1. Both are present in the final union. This establishes an attribution discrepancy without proving the system reasoned over both. Ten matched steps lack a gold hit anywhere: q019, q022, q031, q032, q037 punishment, q042 punishment, q043 step 3, q047 step 1 and both q053 steps. These are observed returned-list misses. The export cannot distinguish candidate generation, fusion rank below cutoff, query wording, incomplete annotations or corpus limitations. q031 is the only baseline-only first hit.

**Partial coverage.** q037, q039 and q052 have own-step hits but incomplete step recall. q037 obtains a second offence ID during the punishment search, still missing punishment evidence. q054 recovers only one of three legal-rule IDs on the provision step. The ledger lists missing IDs for partial and complete misses.

### Calls, retries and trace reliability

The 60 planned steps each have an initial 5/20 call. Nine steps receive a 10/40 retry and five also receive a 15/60 retry. All 74 prefix-assigned call IDs agree with action order and step ID. Final sets agree with last-call sets on all matched steps and the union of last calls equals each query's final set. Five matched steps differ in order from the last call. The [orchestrator](../../src/reasoning/orchestrator.py) merges evidence, so final attachment order is not a new retrieval ranking. Extra steps lack separately exported final lists. Their last calls are proxies only.

Only q041 offence gains an own-step hit on retry, at rank 7. It and q037 are the only queries with additional gold IDs in the final union compared with the first call. Neither changes query hit status. q014, q020, q033, q041 and q042 offence move from partial or unsupported to supported. q019, q037, q038 and q042 punishment stay uncertain through two retries. Intermediate reason details beyond action records are unavailable. No causal retry effect can be inferred from selected difficult cases.

## Failure taxonomy and limits

| Layer | Trace-supported observation | What remains ambiguous |
|---|---|---|
| Plan and alignment | 21 absent types and two occurrence shortfalls | Semantic equivalence, adequacy of decomposition |
| Retrieval | Ten aligned misses absent across all calls | Which retrieval component, if any, is responsible |
| Attribution | One matched cross-step miss and 19 unaligned hits | Downstream use of alternative evidence |
| Sufficiency | Eight matched misses supported, one aligned hit uncertain | Gold completeness and true statutory sufficiency |
| Action policy | 56 supported continuations, 14 retries, four uncertainty stops | Whether additional safeguards would improve decisions |
| Benchmark and inputs | Six external clarification targets, two original uncertainty targets, issue-label disagreements | Independent review and fact observability |

Layers overlap. Only the step cross-tab and query partitions are mutually exclusive at their respective units. Confidence is high for IDs, ranks, branch paths and counts. Causal and legal interpretations remain unresolved. In particular all nine evidence_grounded_retrieval queries were correct only under raw labels. Category composition can drive aggregate differences on this small development pilot. No answer text or baseline decisions were evaluated.

## Reproduce from the repository root

```powershell
$env:HF_HUB_OFFLINE = '1'
$env:TRANSFORMERS_OFFLINE = '1'
.\.venv\Scripts\python.exe -B reports/phase17b/analyze.py
.\.venv\Scripts\python.exe -B -m unittest discover -s reports/phase17b -v
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
```

The default audit regenerates exports in memory and compares bytes. In a separate copy without an export directory, --create writes a new directory exclusively. It refuses replacement. Keep the Phase 17A local protected files available for hash checks. [Eight analysis tests](test_analysis.py) and [103 original tests](regression.log) passed under the repaired Python 3.13.5 environment. The original 140 hashes matched. No Phase 8–16 implementation or output was modified.
