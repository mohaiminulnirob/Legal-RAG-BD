# Phase 20D · Paired statistical and reproducibility audit

19 December 2026 · Development research

## Research objective, hypothesis and controls

[Prospective design and acceptance criteria](PLAN.md). The [research guide](../phase20e/GUIDE.md) defines the shared controls, metrics, archive paths and reproduction environment.

## Implementation, evaluation and observations

[Contrasts](contrasts.csv) pair arms on each question. Where step ratios are needed, resample complete questions and recompute pooled denominators. Use deterministic seed 1912 and percentile 95% intervals, 3000 samples for the principal adaptive comparison, 1000 for secondary contrasts. Within each planner the C and D comparisons use the corresponding original control as reference. Common fixed labels always use Phase 14. Category panels retain denominators. The exact two-sided binomial tail on discordant pairs is a descriptive McNemar diagnostic. No unadjusted significance declarations across the exploratory grid.

|Candidate minus original|Difference in points|Question interval|
|---|---:|---:|
|Exact step recall|+9.68|+1.69 to +19.44|
|All objectives hit|+3.85|0 to +9.80|
|Query recall|+2.12|0 to +5.38|
|Raw agreement|−1.82|−5.45 to 0|
|Dynamic and common fixed agreement|+1.82|0 to +5.45|

Only four questions gained exact step recall. To examine dependence, merge questions connected by any common annotated chunk, producing [32 proxy clusters](clusters.json). Resampling these units gives 0 to +22.22 points for exact step recall. Real scenario families are unknown. Compatible recall also gains 9.68 points. A single q043 action explains the decision deltas. The extra four calls and 140 candidate limits confound decomposition. See [category counts](categories.csv). English only. No held-out or reviewer estimates.

Internal threats include historical control timing, repeated pilot exposure and treatment bundles. External threats include small strata and narrow English jurisdictional coverage. Construct threats include positional section errors, unreviewed annotation alternatives, changing targets and token truncation. Statistical threats include dependence, low discordance and many comparisons. CPU analysis only. No hosted calls for statistics.



## Decision and limitations

Use descriptive paired results. The intervals do not validate a general improvement. Human ordinal and approval-gated comparisons remain unavailable.

The automated regression rerun is independent of scoring. An external reproducibility audit remains pending. These observations do not establish independent legal validity or generalization. Reviewer adjudication and a sealed evaluation remain outstanding.

## Reproduction and verification

From the repository root with the project interpreter, use the following commands. Write fresh outputs only to new destinations.

```powershell
& $py -B reports/phase20d/statistics_dev.py
& $py -B -m unittest discover -s reports/phase20d
```

See the [cumulative regression record](../phase20d/checks/20d.log) and [integrity register](../phase20e/freeze.sha256). The checkpoints are cumulative retrospective checks. Hosted generation ran separately from local scoring.
