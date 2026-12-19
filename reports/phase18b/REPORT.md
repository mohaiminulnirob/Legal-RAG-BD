# Phase 18B · Selective cross-step evidence attribution

18 December 2026 · Exploratory offline replay on the 55-question development benchmark. Independent legal-domain review is pending.

**Recommendation: keep native attribution.** Selective reuse recovered one additional exact step hit under the Phase 14 planner, q051. The Phase 18A planner already put that provision on the corresponding step. The three other transfers in each arm did not match target annotations. No query gained evidence recall, complete objective coverage or decision agreement. All comparisons kept retrieval volume and attachment counts fixed.

## What the experiment measures

[Design](DESIGN.md) · [Allocator](attribute.py) · [Replay driver](replay.py) · [Frozen inputs](../phase18a/fresh/pairs.jsonl)

The [Phase 17B investigation](../phase17b/REPORT.md) identified annotated evidence elsewhere for 20 missed expected steps. [Phase 17C](../phase17c/REPORT.md) demonstrated sensitivity to issue labels. The [Phase 17D design](../phase17d/EXPERIMENTS.md) calls for independently reviewed evidence groups. Those groups are unavailable, so we use annotated ID overlap and full annotated-set coverage as provisional proxies. There are 62 expected evidence-bearing steps and 52 questions with evidence, plus three scope items. Only 8 Phase 14 and 10 Phase 18A questions executed multiple steps. Shared questions across planners are paired observations, not additional independent cases.

Phase 18A recorded 110 executions. We replayed each twice. The original [merge](../../src/reasoning/orchestrator.py) deduplicates by chunk ID in first-seen order on each step. The [execution state](../../src/reasoning/execution_state.py) can terminate before a later planned objective. We reconstruct the original cumulative sequence at every call and check the final list against each trace. The isolated allocator changes attachments only. It uses the generated task, question, positive matches from [existing requirement rules](../../src/reasoning/evidence_rules.py) and the native retrieval history so far. Every prefix is tested without future records. It does not receive expected objectives, annotations, case IDs, decisions or oracle relevance. [Phase 18A](../phase18a/REPORT.md) recorded IDs rather than full text, so we join only observed IDs to canonical original corpus fields. These may differ in formatting from the dense-only retriever's compact text. Original ordered Hybrid RRF lists, retry histories and retained component ranks are preserved. The traces do not contain component rankings for every intermediate call. No missing ranks were invented.

The allocator performs one-for-one replacements after each batch. It preserves the first two native placements and never attaches to a pending step. The retrieval store stays intact. A copied item cannot become a new source. The [ledger](results/ledger.jsonl) records per-query sources, ranked occurrences, all snapshots, rule scores, selected and rejected candidates, and original final component metadata. Retrospective pooling occurs only after scoring assignments. No live retrieval or policy rerun took place. The measured change is placement at frozen decision points. The impact on actual execution remains unknown.

## Four configurations

The planner names control and experimental in the files mean Phase 14 and Phase 18A. Native and reuse are paired inside each planner. The two matching conventions score the same physical transfers. Never sum transfers across conventions.

| Planner | Attribution | Exact recall | Precision | Hit rate | Compatible recall | Precision | Hit rate |
|---|---|---:|---:|---:|---:|---:|---:|
| Phase 14 | Native | 43.01% | 8.66% | 28/62 (45.16%) | 59.68% | 11.83% | 39/62 (62.90%) |
| Phase 14 | Reuse | 44.62% | 8.98% | 29/62 (46.77%) | 61.29% | 12.15% | 40/62 (64.52%) |
| Phase 18A | Native | 52.69% | 10.38% | 34/62 (54.84%) | 69.35% | 13.55% | 45/62 (72.58%) |
| Phase 18A | Reuse | 52.69% | 10.38% | 34/62 (54.84%) | 69.35% | 13.55% | 45/62 (72.58%) |

Macro means include unmatched and unexecuted steps as zeros. A hit requires any target ID. Precision divides target hits by allocated unique IDs. Recall divides by distinct target IDs. Exact alignment locks equal types by occurrence. Provisional compatibility also maps a lone remaining general legal rule to a lone offence or statutory provision. Alignment counts stay 39 and 51 for Phase 14, 45 and 57 for Phase 18A. The only new hit is the same q051 step under either convention. Neither arm lost a step hit.

| Planner | Attribution | Attached query recall | Query precision | Query hit | All objectives hit, exact / compatible | All annotated IDs on own objectives, exact / compatible |
|---|---|---:|---:|---:|---:|---:|
| Phase 14 | Native | 80.13% | 16.59% | 45/52 | 24 / 35 | 22 / 32 |
| Phase 14 | Reuse | 80.13% | 16.78% | 45/52 | 24 / 35 | 22 / 32 |
| Phase 18A | Native | 82.24% | 16.87% | 46/52 | 26 / 37 | 24 / 34 |
| Phase 18A | Reuse | 82.24% | 16.93% | 46/52 | 26 / 37 | 24 / 34 |

Query scores use the union of attached records. Slight precision increases reflect smaller unions. The deduplicated lookup store never changed. Exact full-ID step coverage went from 25 to 26 of 62 for Phase 14 and stayed 31 of 62 for Phase 18A. Compatible counts were 35 to 36 and 41 to 41. Requiring every annotated ID can penalize valid alternatives. No expert determination of necessary evidence is available.

## Transfer audit and failure analysis

| Query | Planners | Incoming local chunk suffix | Source call / rank | Replaced suffix | Annotated target match |
|---|---|---|---|---|---|
| q008 | Both | 11 / 0105 | 1 / 4 | 11 / 0430 | No |
| q041 | Both | 11 / 0352 | 1 / 3 | 11 / 0341 | No |
| q051 | Phase 14 | 24 / 0033 | 1 / 5 | 24 / 0197 | Yes |
| q053 | Both | 11 / 0085 | 1 / 2 | 11 / 0340 | No |

These are record identifiers, not statutory section numbers. Each transfer went from generated step 1 to step 2. q041 allocated at call 3, the others at call 2. All transfers persisted at the target's final snapshot. None displaced a target gold ID. The [transfer CSV](results/transfers.csv) contains exact IDs, scores, terms and source ranks. The [step ledger](results/steps.csv) distinguishes expected IDs from generated IDs.

- **q008.** The incoming record discusses defense of property and mentions theft. The requested definition is a different task. Broad statutory-text acceptance and shared wording let it through. Both arms already had an own hit. Two allocated sets became identical, reducing unique material.
- **q041.** Terms concerning death and provocation appeared in an attempt-related record. The exception cue passed despite a different focus. The displaced record was still present elsewhere. The exception step already had a hit.
- **q051.** Under Phase 14, the procedural call returned the first annotated confession ID at rank 5. The later provision objective inherited it, replacing a translation-related record. The second expected provision objective was still unmatched. Both attached sets became identical. Under Phase 18A both objectives already had the correct IDs without reuse. Neither setting resolves the pilot's separate factual uncertainty.
- **q053.** An exception cue and words about defence matched a record concerning justification and mistake. Neither annotated defence ID was established. A plausible lexical association does not resolve objective relevance.

All selected transfers had **zero explicit focus-token matches** after filtering. Each passed through the requirement gate plus question terms. The secondary lexical signal was too permissive for these generic objectives. The apparent transfer precision was 1/4 for Phase 14 and 0/3 for Phase 18A. These are possible false transfers according to incomplete labels, not independently established legal errors. Candidate counts across snapshots were 31 and 38. Only six and five respectively passed all filters before choosing one per snapshot. No rule was retuned in response to the results.

| Planner | Queries with reuse / multi-step | Transfers / executed steps | Exact matched gold slots / slots | Compatible matched gold slots / slots | Excess assignments across steps |
|---|---:|---:|---:|---:|---:|
| Phase 14 | 4/8 | 4/60 | 29 → 30 / 250 | 40 → 41 / 325 | 33 → 35 |
| Phase 18A | 3/10 | 3/62 | 35 → 35 / 280 | 46 → 46 / 355 | 36 → 37 |

Exact slot-weighted allocation precision rose from 11.60% to 12.00% and stayed 12.50%, respectively. Compatible precision rose from 12.31% to 12.62% and stayed 12.96%. Within-step duplicate IDs were zero. Excess counts sum each query's attached slots minus distinct IDs. Total distinct attached IDs summed per query fell from 337 to 335 and 354 to 353.

## Revisiting all 20 prior misses

[Case-by-case reconciliation](results/prior20.csv) includes original ranks and time-available, retrospective, native and allocated outcomes. The original 20 steps span 19 questions.

- Sixteen had no exact recipient under either plan. These were q004, q006, q007, q012, q014, q017, q020, q025, q026, q028, q030, q035, q044, q046, q048 and q054. Assignment cannot create missing objectives.
- q045 E2, q047 E2 and q051 E2 lacked Phase 14 recipients. All three already hit with Phase 18A.
- q051 E1 was the sole originally aligned miss with evidence elsewhere. It gained the Phase 14 transfer and was already covered under Phase 18A.

Thus Phase 14 had 19 unaligned and one recoverable exact case. Phase 18A had 16 unaligned and four native hits. Under compatible scoring these 20 break down into 11 native hits, eight unaligned and one recovered for Phase 14, versus 15 native hits and five unaligned for Phase 18A. The old pooled count substantially overstated actionable headroom.

## Diagnostic upper bounds, separate from allocation

| Planner and matching | Native hits | Reuse hits | Available at target decision, hits / recall | Full pool for executed targets, hits / recall | Full pool ignoring assignment, hits / recall |
|---|---:|---:|---:|---:|---:|
| Phase 14 exact | 28 | 29 | 29 / 44.62% | 29 / 45.43% | 48 / 75.00% |
| Phase 14 compatible | 39 | 40 | 40 / 61.29% | 40 / 62.10% | 48 / 75.00% |
| Phase 18A exact | 34 | 34 | 34 / 52.69% | 34 / 53.49% | 52 / 80.38% |
| Phase 18A compatible | 45 | 45 | 45 / 69.35% | 45 / 70.16% | 52 / 80.38% |

These use the same 62-step denominator. They ignore the replacement budget and eligibility filters and use annotations only to measure availability. q037 E1 is the sole extra partial recall opportunity for already executed objectives when using later calls. Its second annotated ID arrived during a subsequent punishment search. No new hit was possible because E1 already had one. The last column also credits missing and unexecuted objectives. It is an optimistic availability calculation, never a runtime result.

## Decisions, execution and cost

Frozen paths mean zero observed changes in predictions, calls or targets. The raw agreement was 43/55 for Phase 14 and 42/55 for Phase 18A. Exact conditioned scores stayed 26/55 and 27/55, compatible scores 35/55 and 36/55. Excluding six external clarification cases gives the same numerators over 49. This cannot establish what the original checker or policy would do on changed attachments.

q043 retains the Phase 18A general-rule incompatibility. The first objective reached uncertainty after two retries and the other two stayed pending. It had no earlier objective from which to borrow. Neither the checker nor early stopping was changed.

| Frozen work per arm | Phase 14 | Phase 18A |
|---|---:|---:|
| Calls / returned records / summed candidate limits | 74 / 465 / 1,860 | 78 / 500 / 2,000 |
| Final attachment slots | 370 | 390 |
| Native → reuse median batch, ms | 0.930 → 20.894 | 0.963 → 21.004 |
| Native → reuse p95 batch, ms | 1.440 → 28.575 | 1.193 → 26.750 |
| Added median batch time divided by 55 | 0.363 ms | 0.364 ms |

[Timings](results/timing.json) measure only in-memory attribution with provenance, including candidate logging. One warmup, 31 alternating-order batches of 55 prompts per planner, monotonic high-resolution wall clock. The native branch uses the same store with reuse disabled. This measures incremental selection and logging, not full serving latency. No model, index lookup, disk loading, scoring or live policy cost is included. The original call counts quantify frozen workload. Actual additional retrieval calls were zero.

## Verification and disposition

[Summary](results/summary.json) · [Query comparisons](results/queries.csv) · [Regression log](regression.log) · [Verification log](verification.log) · [Tests](test_attribution.py)

The 143 existing tests and 13 new tests passed. All 140 Phase 17A hashes and [57 earlier artifact hashes](prior.sha256) matched. Native scores reproduce both Phase 18A arms. Prefix isolation tests replay every call with only the records seen to that point. All ordered occurrence lists reconstruct the frozen rankings. No future evidence, within-step duplicates, slot changes or policy modifications were detected.

From the project root, verify with the repaired environment:

```powershell
.\.venv\Scripts\python.exe -B reports/phase18b/replay.py
.\.venv\Scripts\python.exe -B -m unittest discover -s reports/phase18b -v
```

The default command checks the six deterministic exports byte for byte. To regenerate them and sample timing again, provide --create followed by a new directory. Ledger records use control for Phase 14, experimental for Phase 18A. Transfers are repeated once per scoring mode. Initial retrieval fields and candidate costs describe the original returned lists. Final metrics describe the allocated sets.

Keep this allocator offline. A future independently authorized sufficiency study should hold evidence fixed and examine q043 separately. Do not treat the single recovered ID, repeated questions, incomplete annotations or proxy precision as a confirmatory performance estimate. No held-out data were accessed and Phase 18C has not begun.
