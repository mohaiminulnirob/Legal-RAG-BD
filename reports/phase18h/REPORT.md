# Phase 18H · Ablation and comparative evaluation

19 December 2026 · Development research

## Research objective, hypothesis and controls

[Prospective design and acceptance criteria](PLAN.md). The [research guide](../phase20e/GUIDE.md) defines the shared controls, metrics, archive paths and reproduction environment.

## Implementation, evaluation and observations

Use original adaptive as candidate minus repeated planning. Replace adaptive search with one unconditional call per repeated objective for no_adaptation. Reconstruct supportive records, apply the original checker, and require all steps supported with dependencies satisfied to answer. Nonadaptive batch execution can retrieve dependent records but does not accept them on failed prerequisites. Wide static variants distribute 15 outputs and 60 candidates per retriever over each plan. No invented decision scores for conventional retrieval.

|System|Query recall|Query precision|Step hits|All hit|Raw / dynamic / fixed|Calls|
|---|---:|---:|---:|---:|---|---:|
|Conventional 5|75.96%|17.69%|—|—|—|55|
|Conventional 15|91.41%|7.44%|—|—|—|55|
|Adaptive original|80.13%|16.59%|28|24|43 / 26 / 26|74|
|Adaptive candidate|82.24%|16.87%|34|26|42 / 27 / 27|78|
|Repeated static 5 per objective|81.99%|18.14%|35|26|39 / 27 / 28|64|
|Static original plan 15 total|86.54%|7.26%|29|25|43 / 27 / 26|60|
|Static repeated plan 15 total|90.00%|8.18%|38|29|42 / 28 / 27|64|

All 55 conventional top-five lists matched frozen Phase 16. Compare 52 eligible questions for equal-volume wide retrieval. Per-arm single queries are shared where identical. Original and repeated static consume 3120 candidates each. The conventional wide arm spends 3120 on eligible questions plus 180 on scope controls. See [retrieval ledger](retrieval.csv), [exact and compatible summaries](summary.json), [paths](paths.jsonl) and [category tables](../phase20d/categories.csv).

q043, q045, q047 and q051 account for six adaptive step hits gained. q043 also accounts for the raw decision loss. Removing adaptation improves one hit and one fixed match while losing three raw matches. Additional static volume improves repeated-plan hits but single pass has higher query recall.



## Decision and limitations

Keep the repeated planner as a research candidate under the G criterion. Adaptive execution has mixed evidence. Static decomposition is a credible lower-cost alternative at five per step. LLM-only generation is a separate Phase 19 arm. No ablation of absent components.

Static seconds sum measured retrieval durations with reused requests. They omit batch assessment and planning. Static and adaptive differ in both routing and retry opportunities. Even equal output totals do not match model calls or unique evidence. These observations do not establish independent legal validity or generalization. Reviewer adjudication and a sealed evaluation remain outstanding.

## Reproduction and verification

From the repository root with the project interpreter, use the following commands. Write fresh outputs only to new destinations.

```powershell
& $py -B reports/phase18h/ablate.py
```

See the [cumulative regression record](../phase20d/checks/18h.log) and [integrity register](../phase20e/freeze.sha256). The checkpoints are cumulative retrospective checks. Hosted generation ran separately from local scoring.
