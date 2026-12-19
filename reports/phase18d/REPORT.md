# Phase 18D · Budget sensitivity

19 December 2026 · Development research

## Research objective, hypothesis and controls

[Prospective design and acceptance criteria](PLAN.md). The [research guide](../phase20e/GUIDE.md) defines the shared controls, metrics, archive paths and reproduction environment.

## Implementation, evaluation and observations

Native growth uses 5/20, 10/40 and 15/60 returned and candidate limits, stopping when supported. The first offline replay truncated at the initial result. A second implementation accidentally tested zero against a one-based requested retry, producing identical results. Keep that null run as bounded. [Corrected results](corrected/summary.json) translate the counter before applying the intended gate. Permit one wider retry only for a still-matchable unmet requirement, at least one new query-level ID and fewer than three calls used. Stop repeated wording at unchanged depth. A new objective can still make its initial call. Observed maximum three calls per question. Truncation changes the final action to uncertainty and retains original assessment metadata and provenance. Its elapsed estimate sums planning and retained searches.

|Planner / budget|Calls|Candidates|Hits|Query recall|Raw|Fixed|Hits per call|
|---|---:|---:|---:|---:|---:|---:|---:|
|14 native|74|1860|28|80.13%|43|26|.378|
|14 once|58|1160|26|78.53%|40|27|.448|
|14 corrected|68|1520|28|79.49%|42|27|.412|
|18A native|78|2000|34|82.24%|42|27|.436|
|18A once|60|1200|32|79.87%|39|28|.533|
|18A corrected|70|1560|34|80.83%|41|28|.486|

Only 2/14 and 3/16 native retries added a new query-level gold ID. Some still changed objective support. q014 lost an answer despite retaining the hit. q037 lost pooled evidence under both planners and q043 under 18A. Corrected cost estimates were 40.16 and 41.65 seconds. [Call returns](returns.csv) show original and initial replay yields. [Corrected paths](corrected/paths.jsonl) preserve individual decisions.

Fresh static searches on both generated plans distributed identical 15/60 totals across objectives. The [ablation](../phase18h/REPORT.md) reports this equal-budget comparison and single-pass controls. Candidate counts refer to limits per retriever, not exact internal search work.



## Decision and limitations

Reject both reductions. Query recall and raw outcomes declined. The corrected budget saved 18.3% and 22.0% of candidate volume, with equal exact hit counts and complete coverage. No 15% threshold was adopted.

Novelty and requirement tests are bundled. No causal effect is assigned to either alone. Static decomposition does not hold call count constant. These observations do not establish independent legal validity or generalization. Reviewer adjudication and a sealed evaluation remain outstanding.

## Reproduction and verification

From the repository root with the project interpreter, use the following commands. Write fresh outputs only to new destinations.

```powershell
& $py -B reports/phase18d/budget.py
& $py -B reports/phase18d/corrected.py
& $py -B reports/phase18d/static.py reports/phase18d/replication
```

See the [cumulative regression record](../phase20d/checks/18d.log) and [integrity register](../phase20e/freeze.sha256). The checkpoints are cumulative retrospective checks. Hosted generation ran separately from local scoring.
