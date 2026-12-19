# Phase 20E · Pre-manuscript package

19 December 2026 · Development research

## Research objective, hypothesis and controls

[Prospective design and acceptance criteria](PLAN.md). The [research guide](../phase20e/GUIDE.md) defines the shared controls, metrics, archive paths and reproduction environment.

## Implementation, evaluation and observations

[Technical guide](GUIDE.md) and [systems](systems.json) describe the original baselines, candidate selection, workflows, evidence metrics, installation and replay. [Tables and figures](INDEX.md) separate descriptive outcomes from missing assessments. [Evidence register](CONTRIBUTIONS.md) records component choices and unresolved cases. The [release notes](RELEASE.md) define custody and local reproducibility. The [research report](../../FINAL_RESEARCH_REPORT.md) and [readiness decision](../../MANUSCRIPT_READINESS.md) are the project-level checkpoint.

The candidate recovered six exact hits but lost one raw action match. At equal return volume, wide single-pass retrieval exceeded repeated static query recall. Only one conventional output and no adaptive outputs passed technical validation at the quota cutoff. These observations require separate interpretation. Hosted generation consumed 200,057 reported tokens for USD 0 and stopped on HTTP 429. Independent recomputation using serialized traces confirmed exact metrics for both native adaptive arms. The independent.py script uses a second implementation within this workspace. It does not constitute external replication.

Run figures.py with reports/phase19b/snapshot to regenerate vector graphics and CSVs. The small [supplement](supplement.zip) contains source and aggregate artifacts only. The internal manifest covers more files and cannot be independently verified using the ZIP alone.



## Decision and limitations

Freeze the exploratory technical snapshot. Do not claim confirmatory readiness, generalization, legal correctness or validated architectural superiority. No manuscript or Phase 21 work.

The original runtime and all historical outputs are preserved. Credentials and raw hosted records stay outside the supplement. These observations do not establish independent legal validity or generalization. Reviewer adjudication and a sealed evaluation remain outstanding.

## Reproduction and verification

From the repository root with the project interpreter, use the following commands. Write fresh outputs only to new destinations.

```powershell
& $py -B reports/phase20e/independent.py
& $py -B reports/phase20e/verify_snapshot.py
& $py -B reports/phase20e/figures.py reports/phase19b/snapshot
& $py -B reports/phase20e/package.py verify
```

See the [cumulative regression record](../phase20d/checks/20e.log) and [integrity register](../phase20e/freeze.sha256). The checkpoints are cumulative retrospective checks. Hosted generation ran separately from local scoring.
