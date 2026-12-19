# Phase 18C · Requirement-specific sufficiency

18 December 2026 · Exploratory development comparison, 55 pilot queries. Independent legal review is pending.

**Retain the original checker.** The experimental positive pathway unblocked q043 under the repeated-objective planner. Across identical evidence, however, it did not reduce the number of supported steps missing their annotated IDs. It withheld support on more annotated hits, generated additional retries in fresh execution, and decreased raw outcome agreement with both planners. The one-case increase in exact conditioned agreement per planner reverses when original targets are held fixed.

## Inputs and interpretation

[Design and controls](DESIGN.md) · [Checker](checker.py) · [Stage A snapshots](stage_a.jsonl) · [Stage B runs](stage_b/runs.jsonl) · [Summary and confusion matrices](stage_b/summary.json)

The experimental checker uses objective facets, question terms, reference matching, operative wording, type rules and integrity checks. Requirement gaps and candidate IDs are recorded for each assessment. Source and ranking provenance is stored separately in each fresh run. Documentary support never establishes whether user facts satisfy the provision. The factual marker is unassessed throughout. There was no missing-fact detector, oracle fact input, LLM, experimental allocator, benchmark change or new held-out sample.

A hit means at least one pilot chunk ID on the aligned step. A supported miss is a possible false positive. A withheld hit is a possible false negative. Partial, ambiguous and unsupported all count as withheld. Neither proxy is a legal judgment. Gold sets may be incomplete or contain insufficient alternatives. Macro evidence scores include all 62 expected steps, including missing and unreached steps at zero. Query evidence scores use the 52 questions with annotated evidence. Assessment diagnostics use reached and aligned steps only. Exact matching uses issue type and occurrence. Compatible matching adds the frozen Phase 17C generic-to-specific mapping.

## Stage A · Identical evidence and frozen actions

[Reconstruction](fixed.py) recreated 74 Phase 14 and 78 Phase 18A snapshots from the original corpus, frozen ordered ID lists and component ranks. All **152 original assessment dictionaries matched** including support IDs, signals, reasons and gaps. The archived text payloads were not stored independently. Equality is verified at the original checker output. Each alternative rating used the same reconstructed snapshot. [Fixed comparison](stage_b/fixed.csv) contains both ratings under both matching conventions, with the original action retained. Repeated attempts are correlated. Primary comparisons use only the last observed rating of each executed objective.

| Planner | Final reached | Original supported / partial / uncertain / unsupported | Specific supported / partial / uncertain / unsupported |
|---|---:|---:|---:|
| Phase 14 | 60 | 56 / 0 / 4 / 0 | 49 / 7 / 0 / 4 |
| Phase 18A | 62 | 57 / 0 / 5 / 0 | 51 / 7 / 0 / 4 |

Each planner had nine supported final assessments downgraded, six to partial and three to unsupported. Two previously uncertain punishment steps were upgraded under each planner. Phase 18A also upgraded q043 capacity. No experimental uncertainty classification occurred on these snapshots. Ambiguity and integrity paths are tested separately. Live terminal uncertainty can follow retry exhaustion on partial or unsupported ratings.

| Planner and alignment | Supported misses, original → specific | Withheld hits, original → specific | Supported and credited ≥1 target ID |
|---|---:|---:|---:|
| Phase 14 exact | 8/11 → 8/11 | 1/28 → 5/28 | 26 → 22 |
| Phase 18A exact | 6/9 → 6/9 | 2/34 → 5/34 | 31 → 28 |
| Phase 14 compatible | 9/12 → 9/12 | 1/39 → 6/39 | 37 → 32 |
| Phase 18A compatible | 7/10 → 7/10 | 2/45 → 6/45 | 42 → 38 |

**What happened to Phase 17B's eight supported misses?** q022 and the provision objective of q031 lost support. q032, q043, q047, q051 and both q053 objectives retained it on Phase 14. q037 and q042 punishment became new supported misses, cancelling the two reductions. Under Phase 18A the q043 capacity objective instead has an annotated hit, and q051 has both hits natively. The exact withheld hits under the new checker were q010, q018, both q038 objectives and q052. Stage A makes no decision or execution improvement claim.

## Stage B · 220 fresh executions

Each planner used the original checker and the experimental checker. Native retrieval and allocation ran afresh in every arm. Control paths reproduced the respective Phase 18A plans, call IDs, queries, ordered rankings, attached records, assessments, actions and terminal states, excluding timing. Paired plans were unchanged within each checker contrast. The original Phase 16 scorer independently reproduced the exact fresh decision matrix, accuracy and final step and query evidence aggregates.

| Planner / checker | Reached / planned | Continued | Calls | Retries | Returned records | Completed queries | Uncertainty | Total seconds |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 14 original | 60/60 | 56 | 74 | 14 | 465 | 48 | 4 | 43.76 |
| 14 specific | 57/60 | 49 | 79 | 22 | 550 | 44 | 8 | 47.14 |
| 18A original | 62/64 | 57 | 78 | 16 | 500 | 47 | 5 | 46.58 |
| 18A specific | 61/64 | 53 | 83 | 22 | 570 | 44 | 8 | 49.55 |

All arms also had three no-step outcomes. Completed means the orchestrator completed the plan. Continued counts explicit continue actions. Both treatments used five additional calls, while retries rose by eight and six because fewer objectives ran. Summed candidate limits were 1,860 → 2,200 and 2,000 → 2,280. Measured total checker time was 192 → 156 ms and 204 → 165 ms. End-to-end elapsed time rose by 7.7% and 6.4%. These are single-pass descriptive timings. The common in-memory BM25 load optimization excludes repeated index deserialization. Do not compare these times directly to Phase 18A.

### Evidence and outcome agreement

| Planner / checker | Exact step recall / precision / hit | Compatible step recall / precision / hit | Final query recall / precision / hit |
|---|---|---|---|
| 14 original | 43.01 / 8.66 / 45.16% | 59.68 / 11.83 / 62.90% | 80.13 / 16.59 / 86.54% |
| 14 specific | 40.32 / 7.47 / 41.94% | 56.99 / 10.43 / 59.68% | 82.05 / 15.68 / 88.46% |
| 18A original | 52.69 / 10.38 / 54.84% | 69.35 / 13.55 / 72.58% | 82.24 / 16.87 / 88.46% |
| 18A specific | 52.69 / 10.38 / 54.84% | 69.35 / 13.33 / 72.58% | 84.55 / 16.13 / 90.38% |

Exact complete own-step hits declined from 24 to 22 queries and from 26 to 25. Compatible counts fell from 35 to 33 and 37 to 36. Additional searches can improve pooled recall while early termination prevents coverage of other objectives. Fresh exact supported misses were 8/11 → 8/10 and 6/9 → 6/8. Withheld hits were 1/28 → 3/26 and 2/34 → 3/34. These denominators reflect different paths.

| Planner / checker | Raw /55 | Exact conditioned /55 | Exact comparable /49 | Compatible conditioned /55 | Compatible comparable /49 |
|---|---:|---:|---:|---:|---:|
| 14 original | 43 | 26 | 26 | 35 | 35 |
| 14 specific | 40 | 27 | 27 | 34 | 34 |
| 18A original | 42 | 27 | 27 | 36 | 36 |
| 18A specific | 40 | 28 | 28 | 35 | 35 |

Comparable scores omit six externally dependent clarification items. No arm asked a clarification. A conditioned expected answer becomes uncertainty if any gold-bearing objective misses its own annotated hit. With original exact conditioned targets held fixed for each planner, the new decisions score **25/55 for both**, down from 26 and 27. Under original compatible targets both score 32/55, down from 35 and 36. These sensitivity checks preserve the old label even when evidence changes. They expose the target dependency, without establishing the correct decision. The exact and compatible changes differ because q004 receives a different target under the compatibility rule.

## Trace audit

[Paired paths](stage_b/changes.csv) · [Gains and losses](stage_b/paths.json) · [Query metrics](stage_b/queries.csv) · [Step metrics](stage_b/steps.csv) · [Reached final assessments](stage_b/ratings.csv)

Action sequences changed on 11 Phase 14 and 12 Phase 18A questions. Terminal labels changed on eight and nine. The following groups account for all path changes.

| Cases | Observation |
|---|---|
| q004, q008, q018, q022, q031, q052 | Answer → uncertainty on both planners. Each added two retries. q008 and q031 never reached the second objective. q018 retained annotated evidence but only partial support. q052 was a clarification target. |
| q037, q042 | Uncertainty → answer after accepting penalty material without the annotated punishment ID. Two fewer retries each. Broad terms such as caused and death, or dishonestly and property, can match penalties for adjacent tasks. Raw agreement increased while conditioned agreement fell. |
| q010, q033 | Remained answers. q010 needed one extra retry. q033 saved one. |
| q038 | Remained uncertain. The new checker withheld the first offence objective and never reached punishment. The retry count was unchanged, but the target changed from answer to uncertainty. This gained conditioned credit after losing a step hit. |
| q043, Phase 18A only | Uncertainty → answer. The original general-rule branch never produced a positive ID. The experimental capacity profile accepted its annotated record on the first call. Assent and formation then ran and each accepted an annotated record. Three calls in both arms, two fewer retries, one → three executed objectives and zero → three continuations. Query recall improved from 60% to 80%, not full coverage. |

q008 and q038 lost an own-step hit each. q043 recovered two with Phase 18A. q031 gained a query-level hit after retries on the procedural step, yet its provision objective remained unexecuted. q045 and q051 still ended in answer despite the pilot's uncertainty target. Documentary checks cannot supply missing circumstances.

The evidence profile changes were bundled. Some lexical gates depend on literal surface forms and generic normative cues. Relevance can be lost through word variation, while a broad topical overlap can credit the wrong provision. Conflicting content for one source reference is flagged for review, but legal conflicts across authorities and amendment dates are not resolved. The known pilot failure domains influenced design. No scores measure the quality of generated legal prose.

## Disposition and reproduction

Preserve the default systems. A future separate test should isolate the general-rule pathway from the penalty and relevance changes, with independent review of the accepted and rejected records. No follow-on architecture experiment has been started.

From the project root with the repaired environment, verify existing results:

```powershell
$py = '.\.venv\Scripts\python.exe'
& $py -B reports/phase18c/fixed.py
& $py -B reports/phase18c/analyze.py reports/phase18c/stage_b
& $py -B reports/phase18c/paths.py reports/phase18c/stage_b
& $py -B -m unittest discover -s reports/phase18c -v
```

For an independent fresh replication with new timings, choose a new destination:

```powershell
& $py -B reports/phase18c/fresh.py reports/phase18c/replication
& $py -B reports/phase18c/analyze.py reports/phase18c/replication --create
& $py -B reports/phase18c/paths.py reports/phase18c/replication --create
```

[Fresh runner](fresh.py) · [Environment and input digests](stage_b/manifest.json) · [Analysis](analyze.py) · [Target sensitivity](paths.py) · [Regression tests](test_checker.py) · [Verification log](verification.log) · [Earlier artifact hashes](prior.sha256)

Files label Phase 14 as control, Phase 18A as experimental, and the checker as original or specific. Join by planner, checker, mode, query ID and local system step. Stage A call is the one-based query call. The raw fresh traces contain all attempts, including source IDs and ranks. Two alignment views share the same executions and must not be summed.

All 168 tests passed across seven suites, including 156 existing tests and 12 new tests. Hash verification covered 140 protected baseline files and 72 earlier artifacts.
