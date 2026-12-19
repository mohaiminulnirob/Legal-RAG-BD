# Legal-RAG-BD · consolidated research checkpoint

19 December 2026 · development evidence and operational blockers

## Evaluation resume · 19 December 2026

The [resource check and blocker register](reports/resume19c/REPORT.md) supersede the earlier backoff status. At 07:28 Dhaka time the same model responded to a separate 73-token Free availability check. Headers reported 25 daily requests remaining and 7,927 tokens remaining in that minute. Only the daily limit of 200,000 was visible to the researcher. The current daily balance could not be verified against the frozen 100,000-token requirement. No change to the protocol, prompts, reasoning components or model was made.

The [evaluation table](reports/resume19c/evaluation.csv) records 16 unattempted pilot slots and 220 unattempted full-study slots. Study costs were zero and no reliability endpoints are estimable. No pilot verdict or acceptance freeze exists. [Cost accounting](reports/resume19c/cost.json) excludes the separate [availability probe](reports/resume19c/quota.json). The historical 19B packages retain 120 nonempty slot outputs per reviewer. See the [coordinator guide](reports/resume19c/COORDINATOR.md) and [confirmatory prerequisites](reports/resume19c/HOLDOUT.md). All 220 regression tests passed. Use [the latest verifier](reports/resume19c/checkpoint.py) for archived document versions.

## Phase 19C reliability addendum

The [failure audit](reports/phase19c/FAILURES.md) reconciled all 220 historical slots and replayed the original decisions for 98 distinct returned responses. All 36 malformed or empty outputs reached the 1000-token limit. All 62 complete responses parsed. Eighteen had wrong field types, and 14 had at least one quotation defect. Errors overlap. Prohibited prose references can describe real sources. No independent legal conclusions follow.

The [isolated generation repair](reports/phase19c/REPORT.md) uses strict schema requests, a larger shared completion budget with low reasoning effort, model-selected source spans, deterministic quotation rendering and explicit terminal checks. All 201 prior and 16 new tests passed. The earlier HTTP 429 blocked the 13-request pilot. Full evaluation has no pilot clearance. No new hosted answers, technical pass rates or legal quality comparisons exist. The selected reasoning system, earlier metrics and hosted records are unchanged. See [version-aware verification](reports/phase19c/verify.py) for the archived 20E report copies.

**The repeated-objective planner improved annotated step coverage on the pilot. Reliable improvements in decision quality and generated legal answers have not been demonstrated.** This record closes the available pre-manuscript work. The original conventional and adaptive implementations remain available unchanged.

## Architecture and study design

[Technical guide](reports/phase20e/GUIDE.md) · [Configuration](reports/phase20e/systems.json) · [Contributions and limitations](reports/phase20e/CONTRIBUTIONS.md) · [All tables and vector figures](reports/phase20e/INDEX.md)

The primary intervention is opt-in repeated-objective planning with native hybrid retrieval, per-step evidence, bounded retries, explicit fact handling and decision controls. Fixed-evidence analysis, fresh retrieval, archived path replay and hosted generation are identified separately. The 36 retrieval questions and 55 reasoning questions are development data. No gold annotations enter the selected runtime. Annotation overlap remains provisional. No independent or sealed sample was available.

## Development results

|System|Query recall|Exact step recall|All steps hit /52|Raw /55|Dynamic /55|Common fixed /55|Calls|
|---|---:|---:|---:|---:|---:|---:|---:|
|Conventional top five|75.96%|—|—|—|—|—|55|
|Original adaptive|80.13%|43.01%|24|43|26|26|74|
|Candidate|82.24%|52.69%|26|42|27|27|78|
|Candidate with static five per objective|81.99%|53.76%|26|39|27|28|64|

Conventional retrieval has no native action labels or step plan. Exact own-step hits rose 28 to 34 across 62 expected objectives. Compatible step recall rose 59.68% to 69.35%. Aligned steps rose 39 to 45. Gains were confined to q043, q045, q047 and q051. The original and candidate returned 465 and 500 records with 1860 and 2000 candidate limits per retrieval branch. Timings were 43.76 and 46.58 seconds on existing warmed runs. At equal 15/60 output and candidate volume on evidence-bearing questions, static original and repeated planning reached 86.54% and 90.00% query recall. Wide conventional reached 91.41%, with lower precision than conventional top five. No universal adaptive advantage follows.

## Phase decisions

- [18C.1](reports/phase18c1/REPORT.md) reassessed 152 frozen snapshots and ran 110 fresh executions. General-rule support enabled q043 under repeated planning. One common fixed match was lost versus the candidate. Exclude.
- [18D](reports/phase18d/REPORT.md) preserved the initial counter error and reported corrected replay. Candidate savings came with lower pooled recall and raw agreement. Exclude.
- [18E](reports/phase18e/REPORT.md) detected all six expected clarification questions and flagged q026 unnecessarily. Concept proxy coverage was 9/15. No human materiality or continuation judgments. Exclude.
- [18F](reports/phase18f/REPORT.md) reduced answers against fixed uncertainty from 22 to 20 and lost three raw matches. Exclude.
- [18G](reports/phase18g/REPORT.md) selected repeated planning alone. Neither experimental attribution nor the full sufficiency checker was included. [18H](reports/phase18h/REPORT.md) found mixed ablations with credible static alternatives.
- [19A](reports/phase19a/REPORT.md) defined the structured interface and twelve-dimension review rubric. [19B](reports/phase19b/REPORT.md) ran a partial hosted development batch. Direct scope, ambiguity, limits, exceptions and source conflicts still need human assessment.
- [20A](reports/phase20a/REPORT.md) prepared review and mapping custody. [20B](reports/phase20b/REPORT.md) provides sample-size scenarios and validation tools. [20C](reports/phase20c/REPORT.md) remains an unapproved confirmation protocol. None provides independently validated results.
- [20D](reports/phase20d/REPORT.md) measured paired differences. The 95% descriptive interval for +9.68 points exact step recall was +1.69 to +19.44 on question resampling and 0 to +22.22 using 32 proxy dependence groups. Shared evidence is an imperfect family proxy. [20E](reports/phase20e/REPORT.md) consolidates the package.

## Generation cutoff

Free-tier Groq Responses returned 98 distinct model payloads. The 99th attempt received HTTP 429. Of 169 distinct requests, 70 were untouched and one failed. Shared inputs map 98 returns to 125 of 220 system slots. Provider completion occurred on 62 distinct responses and the output cap interrupted 36. Reported usage was 123,323 input and 76,734 output tokens, USD 0. Seventeen distinct responses passed the strict technical validator, consisting of 16 source-free outputs and one conventional response. No adaptive response passed. This is a failure of the tested format and output pipeline. The evidence and citation burden differs across arms and technical acceptance does not determine legal quality.

The [technical ledger](reports/phase19b/snapshot/ledger.csv) preserves failed and missing slots. Two restricted randomized reviewer packages contain all 120 nonempty slot outputs each. The coordinator must keep assignments private and resolve any masking or rights issues before use. No human ratings or external review have been supplied. Full generation requires restored free quota. The live requests are not repeatable predictions of future hosted performance.

## Audit and stopping point

[Final test record](reports/phase20d/checks/20e.log) · [Integrity register](reports/phase20e/freeze.sha256) · [Technical ZIP](reports/phase20e/supplement.zip) · [Release notes](reports/phase20e/RELEASE.md)

All 168 prior and 33 additional tests passed. Protected baseline hashes (140) and previous research artifacts (92) matched. A separate calculation from native traces verified the principal exact metrics. Cumulative tests were applied retrospectively to successive suites. Hosted generation continued during independent preparation of statistical and review infrastructure. Those activities did not access holdout data or change the frozen prompts. No external replication, qualified legal assessment, current-law certification or confirmatory evaluation has occurred.

See [MANUSCRIPT_READINESS.md](MANUSCRIPT_READINESS.md) for the remaining gates. No manuscript or Phase 21 work was begun.
