# Phase 18A · Repeated-objective planner experiment

18 December 2026 · Exploratory results on the existing 55-question development pilot. Independent legal review is pending.

**Keep the Phase 14 planner as the default.** Decomposition improved the placement of annotated evidence, but only four questions changed. Two of the four gained complete own-step hits. The only changed terminal decision helped the evidence-conditioned metric and hurt raw annotation agreement. No generated answers, legal correctness or held-out performance were evaluated.

## What ran

The [design and architecture](DESIGN.md) describe the query-only [experimental module](experimental.py). Both arms ran real Hybrid RRF retrieval, the existing query analyzer, a new execution state and the unchanged orchestrator. Only the plan supplied to that state differed. The original planner remains the control. The variant changes objective count, type, wording, corresponding existing evidence codes and order together. Those factors cannot be separated by this comparison.

The 110 fresh executions used the same model, BM25 and a temporary Chroma copy. No result reuse across arms. Initial top 5, candidate depth 20, two retries, one clarification allowance, no oracle facts or LLM. The control agreed with the corrected Phase 16 traces on plan IDs, types and requirements, all 74 call settings, query strings, step IDs and ordered chunk IDs, final pooled ID sets, action decisions and terminal states. The other 51 prompts had identical plans, attached evidence, assessments, actions and terminal states across arms. No query-specific overrides, gold inputs to planning, new default configuration or held-out data were used.

## Planning, execution and evidence

Exact and compatible matching follow [Phase 17C](../phase17c/REPORT.md). Compatible matching locks exact pairs first, then permits one remaining general legal-rule objective to pair with one remaining offence or statutory provision objective. It is a provisional sensitivity check. Assignment counts are structural proxies. An aligned step can be pending when a prior step terminates the run.

| Metric | Control | Experimental | Change |
|---|---:|---:|---:|
| Planned objectives | 60 | 64 | +4 |
| Executed objectives | 60 | 62 | +2 |
| Exact alignment, 62 expected | 39 (62.90%) | 45 (72.58%) | +6 |
| Compatible alignment | 51 (82.26%) | 57 (91.94%) | +6 |
| All expected objectives assigned, exact, 52 queries | 31 (59.62%) | 35 (67.31%) | +4 |
| All assigned and reached, exact | 31 | 34 | +3 |
| All expected steps have ≥1 own hit, exact | 24 | 26 | +2 |
| All assigned / reached / hit, compatible | 43 / 43 / 35 | 47 / 46 / 37 | +4 / +3 / +2 |
| Generated steps without a pairing, exact / compatible | 21 / 9 | 19 / 7 | −2 / −2 |
| Repeated objective strings / search strings within a plan | 0 / 0 | 0 / 0 | 0 / 0 |

All four changed queries had repeated expected types, comprising nine expected steps. Exact assignment rose from 3/9 to 9/9, executed matched objectives from 3/9 to 7/9 and own-step hits from 0/9 to 6/9. Four new repeated-type pairs were planned and three executed. None of the three had identical evidence sets. No exact textual duplicates were found. Unpaired steps are review candidates, not proven unnecessary. Semantic duplication and necessity require independent judgment.

| Evidence scope | Recall, control → variant | Precision, control → variant | Hit, control → variant |
|---|---:|---:|---:|
| First call per exact step | 41.40% → 51.08% | 9.03% → 10.97% | 43.55% → 53.23% |
| Final exact step | 43.01% → 52.69% | 8.66% → 10.38% | 45.16% → 54.84% |
| First call per compatible step | 58.06% → 67.74% | 12.58% → 14.52% | 61.29% → 70.97% |
| Final compatible step | 59.68% → 69.35% | 11.83% → 13.55% | 62.90% → 72.58% |
| First query call | 78.53% → 78.91% | 18.08% → 18.46% | 86.54% → 86.54% |
| Final query union | 80.13% → 82.24% | 16.59% → 16.87% | 86.54% → 88.46% |

Macro means use 62 gold-bearing expected steps or 52 evidence-bearing queries. Missing and unexecuted steps earn zero. Initial precision uses five as denominator. Final precision uses the distinct attached ID count. Hit requires at least one gold ID and recall divides by distinct gold count. Only one additional query gained any final hit. Six new own-step hits include **four whose IDs were already in the control query union** (q045 discovery, q047 detention and both q051 IDs). The other two are q043 capacity and q045 statement. Reorganization and focused searches therefore account for much of the measured step gain. This is separate from retrieving previously absent IDs.

## Decisions

| Agreement against | Control | Experimental |
|---|---:|---:|
| Original annotations | 43/55 (78.18%) | 42/55 (76.36%) |
| Exact conditioned | 26/55 (47.27%) | 27/55 (49.09%) |
| Exact conditioned excluding six external clarification items | 26/49 (53.06%) | 27/49 (55.10%) |
| Compatible conditioned | 35/55 (63.64%) | 36/55 (65.45%) |
| Compatible conditioned excluding external items | 35/49 (71.43%) | 36/49 (73.47%) |

No conditioned scoring target changed between arms under either rule. Only q043 switched from answer to uncertainty. Its annotation expects answer, while two missing own-step hits keep the conditioned target at uncertainty. The exact uncertainty row went from 22 answer / 3 uncertainty to 21 / 4. The equivalent compatible row went from 13 / 3 to 12 / 4. The six external clarification items still received answer decisions. Full matrices appear in [summary.json](fresh/summary.json).

## Paired case audit

| ID | Planned / executed, control → variant | Exact own hits | Query recall | Calls | Decision |
|---|---|---|---|---|---|
| q043 | 1/1 → 3/1 | 0/3 → 1/3 | 0% → 60% | 1 → 3 | answer → uncertainty |
| q045 | 1/1 → 2/2 | 0/2 → 2/2 | 50% → 100% | 1 → 2 | answer → answer |
| q047 | 1/1 → 2/2 | 0/2 → 1/2 | 50% → 50% | 1 → 2 | answer → answer |
| q051 | 2/2 → 2/2 | 0/2 → 2/2 | 100% → 100% | 2 → 2 | answer → answer |

**q043 · agreement.** Capacity, assent and formation were planned. The capacity ID ranked first in all three calls. At depth 15, formation and one assent ID appeared at ranks 13 and 14 on the capacity step. The first assessment was unsupported, then uncertain twice. The [general-rule branch](../../src/reasoning/evidence_rules.py) records generic cues as ambiguous and has no positive match path for this requirement. The unchanged policy stopped before assent or formation. This is a concrete planner/checker incompatibility. The conditioned gain came from stopping, not completion. Do not deploy this path unchanged.

**q045 · statement and discovery.** A single procedural step became two statutory searches. The first search already found both IDs at ranks 1 and 2, and the second found its own ID at rank 1. Final query precision rose from 20% to 22.22%. The original annotation still expects uncertainty because of unresolved circumstances. Both checks passed. The statutory-text test accepts nonempty section text with a section ID, which alone does not establish factual sufficiency.

**q047 · arrest and continued detention.** The control found the detention ID at rank 2 on its sole call. The first new search lost this hit. The second restored the detention ID at rank 1 but neither retrieved the arrest ID. Query precision fell from 20% to 12.50%. The additional call improved placement only. Both steps passed the procedure checker and the answer decision remained inconsistent with the conditioned target.

**q051 · statement and discovery.** Both IDs were already present. With identical call count, each specialized search ranked its corresponding ID first. The two sets intersected in four of six distinct IDs (Jaccard 0.667), compared with 0.111 on q045 and 0.250 on q047. The second search may be redundant for query-level availability. The pilot expects uncertainty, yet both variants chose answer. q045 and q051 are closely related scenarios, reducing independent evidence of generalization.

## Computational overhead

| Measure | Control | Experimental |
|---|---:|---:|
| Search calls | 74 | 78 |
| Returned records | 465 | 500 |
| Per-query unique counts summed | 337 | 354 |
| Sum of candidate limits | 1,860 | 2,000 |
| Total paired-arm elapsed time | 129.73 s | 136.89 s |
| Median / nearest-rank p95 | 1.99 / 7.27 s | 2.09 / 7.16 s |
| Analyzer plus planner across 55 prompts | 15.86 ms | 27.33 ms |
| Four changed questions only | 10.47 s | 19.79 s |

The overall increase was 5.41% in calls, 7.53% in returned records and 5.52% in measured elapsed time. On the four changed prompts, calls rose from 5 to 9 and elapsed time rose about 89%. Unchanged prompts took 119.26 versus 117.09 seconds. These single-pass measurements are sensitive to CPU load and caching. Candidate depth is a work proxy, not actual candidate scoring time. Two additional calls reflect new executed steps and two reflect q043 retries. The study did not impose the same total per-query budget proposed in Phase 17D. Relative to the single first call, final union improvements include additional search opportunity. A budget-matched replication is needed before crediting the gain solely to better planning.

## Verification and limits

[Raw pairs](fresh/pairs.jsonl) include both arms, objective text, requirements, dependencies, evidence IDs and ranks, assessments, decisions, ordered calls and timings. [Run manifest](fresh/manifest.json) records input and script hashes, model snapshot and package versions. Python 3.13.5, two Torch threads, 35,630 indexed sections. [Query ledger](fresh/queries.csv), [step ledger](fresh/steps.csv) and [paired deltas](fresh/deltas.csv) are keyed by mode and query, with expected step ID for step rows. Delta is experimental minus control. first-call fields in the two ledgers refer to the query's first call and each matched step's first call respectively.

[Verification log](verification.log) records 103 original, 8 Phase 17B, 8 Phase 17C, 13 Phase 17D and 11 [new tests](test_planner.py), all passing. The Phase 17D suite rechecked 140 protected hashes and 30 previous artifacts. [compare.py](compare.py) regenerated the four summaries byte for byte. [crosscheck.py](crosscheck.py) independently supplied both fresh trace arms to the unchanged Phase 16 scorer. Its exact evidence, confusion, accuracy and cost figures agree. It supplies historical Phase 8 IDs solely to satisfy the original function signature. Neither planner uses them.

```powershell
.\.venv\Scripts\python.exe -B reports/phase18a/compare.py reports/phase18a/fresh --verify
.\.venv\Scripts\python.exe -B reports/phase18a/crosscheck.py reports/phase18a/fresh
.\.venv\Scripts\python.exe -B -m unittest discover -s reports/phase18a -v
```

The English cue lists reflect known pilot failure domains. Four exposed examples cannot validate a general improvement. The experimental planner has no deployment switch in the default system. A future, separately authorized attribution study should freeze the planner and retrieval inputs and distinguish new evidence from reassignment. Flag q043 for separate requirement review. Independent legal reviewers must assess both arms' new objectives without evidence or scores before any confirmatory conclusion. Phase 18B has not started.
