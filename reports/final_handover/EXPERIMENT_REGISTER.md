# Unified experimental register

**Status describes execution. Decision describes use.** Completed tests can reject a variant. Partial runs retain unobserved denominators. Blocked means a prerequisite is missing. Unattempted means zero executions. Links identify authoritative designs and ledgers. R36 denotes the retrieval pilot. D55 denotes the reasoning pilot, 52 evidence-bearing queries and 62 expected steps. O is original adaptive, P is repeated planning. Action triples are raw / dynamic / common fixed counts out of 55. Unless linked to [paired contrasts](tables/contrasts.csv), results are descriptive with no reported inferential interval. A missing duration means unreported here, never free computation.

## Retrieval, controls and scoring

|Study and status|Question and comparison|Result and work|Disposition|
|---|---|---|---|
|[Corpus and indexes](history/PROJECT_STATUS.md) · completed engineering|Can sections retain source identity and support lexical and vector search?|35,633 unique, 35,630 indexed in each branch. Offline CPU build. Parallel label-only dense metadata update.|Keep original snapshot. v2 is distinct, currency unresolved.|
|[R36](tables/retrieval.csv) · completed|BM25 vs dense vs fused vs cross-encoder on top 20|Recall@5 69.44 / 75.00 / 83.33 / 75.00%. MRR .542 / .593 / .673 / .609. Rerank up to 720 pairs.|Select hybrid. Reject reranking for this baseline.|
|[Grid](../../data/benchmark/ablations/2026-09-20/aggregate_results.json) · completed|48 R36 combinations of branch depth, rank constant and weights. Separate murder diagnostic excluded.|Best MRR@10 .692008 at 100/60/.8:1.2. Best top five 32/36 at e.g. 100/100/.6:1.4 vs 30/36 control. Fivefold candidate depth, cached rankings.|Keep 20/60/1:1. Different maxima and reused sample.|
|[8–15](history/PROJECT_STATUS.md) · completed infrastructure|Can single retrieval and bounded multistep paths share auditable inputs?|Unit and CLI checks, 55 annotated development scenarios. No comparative answer ratings.|Retain controls. Component tests alone cannot rank systems.|
|[16 and 17A](../phase17a/REPORT.md) · completed|Conventional top five vs O on D55. Audit corrected comparison 1.1.|55 vs 74 calls, 275 vs 465 returned. Query recall 75.96 vs 80.13%. O raw 43, conditioned 26. Archive audit reproduced aggregates and 103 tests.|Reference, unequal opportunities. Earlier comparison superseded.|
|[17B](../phase17b/REPORT.md) · completed offline|Trace the 34 own misses across 74 calls.|19 unaligned with evidence elsewhere, four unaligned without, one aligned elsewhere and ten aligned absent. No new searches.|Investigate alignment before attribution.|
|[17C](../phase17c/REPORT.md) · completed sensitivity|D55 exact vs compatible vs wording vs query pool on identical traces.|28 / 39 / 34 / 48 hits. Dynamic agreement 26 / 35 / 32 / 40. No inference calls.|Keep exact reference. Others diagnostic. Independent semantic comparison blocked.|
|[17D](../phase17d/REPORT.md) · completed infrastructure|Can external links and disputes be validated and pinned?|Two original stages, 65 and 55 rows. Two section discrepancies documented. No reviewer data.|Technical release only. Adjudicated rescoring unattempted.|

## D55 component decisions

|Study and status|Comparison and estimand|Result and work|Disposition|
|---|---|---|---|
|[18A](../phase18a/REPORT.md) · completed fresh|O vs P. Does separating repeated objectives place evidence better?|110 executions. Exact recall 43.01 to 52.69%, hits 28 to 34. 74 to 78 calls, 129.73 to 136.89 s in this run.|Retain for selection. Raw agreement lost one.|
|[18B](../phase18b/REPORT.md) · completed fixed replay|Native vs at most one earlier top-five transfer per active objective. Require requirement support and lexical advantage, protect first two slots.|O 4 transfers, one target overlap, 28 to 29 hits. P 3 transfers, zero overlaps, 34 unchanged. Frozen 74/78 calls. Added median about .36 ms per question.|Exclude. No P gain, extra duplicate assignments. Live intervention unattempted.|
|[18C A](../phase18c/REPORT.md) · completed offline|Native vs lexical requirement profiles on 152 snapshots. Preserve attachments, distinguish conflicts and facts.|Reached O/P supported misses 8/6 unchanged. Withheld hits 1 to 5 and 2 to 5. Zero new retrieval.|Insufficient discrimination. Fixed assessments cannot change paths.|
|[18C B](../phase18c/stage_b/changes.csv) · completed fresh|Two planners × two checkers, 220 executions.|O treatment 40/27/25, 79 calls, 47.14 s. P treatment 40/28/25, 83 calls, 49.55 s. Five extra calls each.|Exclude. Raw and fixed losses despite dynamic gain.|
|[18C.1](../phase18c1/REPORT.md) · completed replay and fresh|Only general-rule positive pathway. 152 snapshots and 110 new executions.|O unchanged, 74 calls, 43.71 s. P 36 hits, 43/27/26, 78 calls, 46.46 s. q043 reached all three objectives.|Exclude. Lost one fixed match versus native P, violating rule.|
|[18D](../phase18d/REPORT.md) · completed prefix replay|No widening vs original retries vs gated single widening. Original bounded run used the wrong retry index.|Once O/P 58/60 calls and 26/32 hits. Corrected O/P 68/70 calls, 1,520/1,560 candidates per branch, 28/34 hits, raw 42/41. No new live calls.|Supersede faulty bounded rows. Reject reductions. Corrected query recall fell to 79.49/80.83%.|
|[18E](../phase18e/REPORT.md) · completed overlay|O vs terminal missing-fact screen. Seven scripted continuations.|6/6 clarification cases found, 6/7 precision, 9/15 concept recall proxy. 48/32/32. About 8 ms for 55 traces.|Exclude. Extra q026 violated zero extras. Scripted replies do not validate materiality.|
|[18F](../phase18f/REPORT.md) · completed overlay|Require supported dependencies and a positive record ranked by both branches.|Fixed uncertainty answered 22 to 20, unwarranted uncertainty 1 to 2. 40/27/27. About .36 ms batch.|Exclude. Three raw matches lost. Branch agreement cannot prove support.|
|[18G](../phase18g/PLAN.md) · completed selection|Higher exact recall, no more supported misses, at most one net loss each raw and common fixed.|110 archived paths checked. P 6 vs 8 supported misses, 42/27/27 vs 43/26/26.|Select P alone for research. No default change or independent replication.|
|[18H](../phase18h/REPORT.md) · completed|Remove adaptation or distribute 15 outputs and 60 candidates per branch per eligible query.|Static P five per objective 35 hits, 39/27/28, 64 calls. Wide O/P 29/38 hits. Conventional wide highest pooled recall 91.41%.|Keep comparators. Adaptive superiority unsupported. See [budgets](tables/budgets.csv).|

## Generation, statistical work and blocked studies

|Study and status|Comparison and work|Outcome and disposition|
|---|---|---|
|[19A](../phase19a/REPORT.md) · completed infrastructure|Four-arm structured interface and 12-dimension rubric.|Technical gate implemented. No ratings.|
|[19B](../phase19b/snapshot/cost.json) · partial|220 D55 assignments, 169 distinct. 99 attempts, 98 returns, one 429, 70 untouched. 222.93 s, 200,057 tokens, USD 0.|62 complete, 36 interrupted, 17 distinct strict passes. No four-arm valid paired subset. Preserve separately.|
|[19C](../phase19c/FAILURES.md) · completed audit|Replay of 98 distinct returns. Inspect truncation and validation. No generation in audit.|36 cap failures, 18 field-type and 14 quote problems among complete outputs. Categories overlap. Initial quota block later lifted.|
|[19C.1](../hosted19c/REPORT.md) · completed pilot, failed|Four questions × four systems. 13 distinct normal returns, 21,616 tokens, 11.824 s, USD 0. Separate 73-token check.|3/16 strict, 2/13 distinct. Seven limitation, four prose, one length and one terminal first failures. Close version.|
|[19C.2 replay](../phase19c2/ROOT_CAUSES.md) · completed offline|Change only deterministic limitation in memory on 16 historical outputs.|3 to 7 passes, four terminal conflicts remain. No hosted inference or historical replacement.|
|[19C.2 pilot](../phase19c2/REPORT.md) · partial, irrevocably failed gate|Six questions × four systems. 15/16 distinct attempted, 49.634 s, USD 0, 11,701 metered tokens plus unknown failure usage.|7 normal abstentions, 8 HTTP 400s, 1 untouched. 12/24 strict including 5 local. Close iteration.|
|Both full 19C schedules · unattempted|Separate 220 slots each. 169 potential calls in v1. In v2 15 local routes and 161 potential calls before reuse.|Zero full-stage executions. No mixed score, full results or full review packets.|
|[20A](../phase20a/REPORT.md) · prepared, human scoring blocked|Separate candidate mapping and evidence custody. No inference.|No authenticated submissions or adjudicated comparisons.|
|[20B](../phase20b/REPORT.md) · planning complete|25% assumed discordance, 10% attrition. 5/10/15 point scenarios require 873/219/97 independent items, 1,134/284/126 with paired families and .3 correlation.|Illustrative power only. No approved sample or sealed data.|
|[20C](../phase20c/REPORT.md) · blocked, execution unattempted|Proposed paired endpoint and exclusive reservation checks.|No approval, reservation, inference or confirmatory result.|
|[20D](../phase20d/REPORT.md) and [20E](../phase20e/REPORT.md) · completed offline|Paired development uncertainty and snapshot audit. Reused traces.|[Intervals](RESULTS_SUMMARY.md) sensitive to dependence. Technical archive, no new sample.|

See [all retained reasoning rows](tables/reasoning.csv), [full original table including the superseded arm](../phase20e/tables/performance.csv), [hosted denominators](tables/comparison.csv) and [latency](tables/cost.csv). Never sum repeated control rows as independent trials.
