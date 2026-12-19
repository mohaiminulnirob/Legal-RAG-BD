# Phase 20A · Independent adjudication preparation

19 December 2026 · Development research

## Research objective, hypothesis and controls

[Prospective design and acceptance criteria](PLAN.md). The [research guide](../phase20e/GUIDE.md) defines the shared controls, metrics, archive paths and reproduction environment.

## Implementation, evaluation and observations

Retain original Phase 17C and 17D materials. Candidate preparation exports [masked plans](A.json) for 55 questions, 62 expected steps and 64 generated objectives. Reuse the complete 65-row blank form with scope judgments. [Instructions](WORKFLOW.md) distinguish the shorter worksheet. B.json includes the second-stage texts, candidate evidence, alternate q043 pathway and factual flags. Use only after locking A. Local setup costs one corpus scan and no model calls.

No independent submissions, agreements, adjudications or corrected annotations are available. Two section-label disputes remain flagged. Search extracts from the [government chapter](https://bdlaws.minlaw.gov.bd/act-11/act-chapter-print-19.html) are consistent with the earlier investigation, but direct full-page refresh was unsuccessful. The exception chunk may need multiple pinpoints.



## Decision and limitations

Block release, legally validated rescoring and corpus correction. Preserve both original snapshots and separate private coordinator storage.

There is no basis to assert a legal improvement or regression. Independent qualifications, authorization and validation are outstanding. These observations do not establish independent legal validity or generalization. Reviewer adjudication and a sealed evaluation remain outstanding.

## Reproduction and verification

From the repository root with the project interpreter, use the following commands. Write fresh outputs only to new destinations.

```powershell
& $py -B reports/phase20a/prepare.py
& $py -B -m unittest discover -s reports/phase20a
```

See the [cumulative regression record](../phase20d/checks/20a.log) and [integrity register](../phase20e/freeze.sha256). The checkpoints are cumulative retrospective checks. Hosted generation ran separately from local scoring.
