# Phase 18C1 · General-rule sufficiency ablation

19 December 2026 · Development research

## Research objective, hypothesis and controls

[Prospective design and acceptance criteria](PLAN.md). The [research guide](../phase20e/GUIDE.md) defines the shared controls, metrics, archive paths and reproduction environment.

## Implementation, evaluation and observations

The original general-rule matcher supplied ambiguous IDs only. target.py calls the original checker and promotes a sole relevant_legal_rule requirement only with a recognized Phase 18C objective profile, a positive C verdict and both facets in every accepted document. Unrelated requirements and negative assessments pass through. The inherited explanations preserve sources and leave factual support unassessed. This narrow lexical test cannot establish legal entailment.

All 152 frozen assessments matched their original reconstruction. Three changed calls were repeated snapshots of one Phase 18A capacity objective on q043. No other frozen rating changed. The Phase 18C fresh worker ran both new arms against the copied original index. Original and full C controls use archived Phase 18C executions. The inherited manifest names that worker's original checker, so use the separate freeze register for target.py and its fixed.jsonl.

|Planner and checker|Continued|Own hits|All hit|Raw|Dynamic|Common fixed|Calls / retries|Seconds|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|14 original|56|28|24|43|26|26|74 / 14|43.76|
|14 full|49|26|22|40|27|25|79 / 22|47.14|
|14 targeted|56|28|24|43|26|26|74 / 14|43.71|
|18A original|57|34|26|42|27|27|78 / 16|46.58|
|18A full|53|34|25|40|28|25|83 / 22|49.55|
|18A targeted|60|36|27|43|27|26|78 / 14|46.46|

The targeted 18A arm reached all 64 planned steps, avoided the one early termination and reduced withheld hits from two to one. Six supported misses remained. Phase 14 stayed at eight and one respectively. Exact step recall rose from 52.69% to 55.38% under 18A. q043 changed from uncertainty to answer with three successful objectives at three calls. Its conditioned label also changed. Full C additionally changed other questions, including q037 and q042. See [all scores](summary.json) and [fixed evidence](live/fixed.jsonl).



## Decision and limitations

Exclude the targeted checker. Relative to the original 18A decisions on the same fixed Phase 14 targets, agreement fell by one. The 18A-specific frozen target also requires uncertainty on q043 and loses that case. Raw agreement improved by one. This trade-off fails the no-loss gate, even if the old target proves too strict. No tuning.

The two new arms are live. Historical control timings are descriptive. The rule uses profiles developed on this pilot. These observations do not establish independent legal validity or generalization. Reviewer adjudication and a sealed evaluation remain outstanding.

## Reproduction and verification

From the repository root with the project interpreter, use the following commands. Write fresh outputs only to new destinations.

```powershell
& $py -B reports/phase18c1/score.py
& $py -B reports/phase18c1/target.py reports/phase18c1/replication
```

See the [cumulative regression record](../phase20d/checks/18c1.log) and [integrity register](../phase20e/freeze.sha256). The checkpoints are cumulative retrospective checks. Hosted generation ran separately from local scoring.
