# Phase 18F · Decision safeguards

19 December 2026 · Development research

## Research objective, hypothesis and controls

[Prospective design and acceptance criteria](PLAN.md). The [research guide](../phase20e/GUIDE.md) defines the shared controls, metrics, archive paths and reproduction environment.

## Implementation, evaluation and observations

gate.py replays final decisions independently of fact detection. Require all dependencies resolved, the latest assessment supported with no missing requirements, and at least one accepted record ranked by both retrievers. Keep evaluating independent reached steps even after another fails. Unreached steps cannot support a conclusion. Pending facts permit a single clarification then uncertainty. Information is conditional. This single forward pass cannot loop or trigger more retrieval.

The overlay changed q031, q033, q046 and q048 from answer to uncertainty. Raw agreement fell from 43 to 40. Exact fixed and dynamic agreement rose from 26 to 27. Fixed unsupported-answer proxies fell from 22 to 20, unnecessary uncertainty rose from one to two, and fixed justified answers fell from 20 to 19. q033 retained an annotated hit. q048 required clarification. Native execution stayed at 60 reached, 56 continue actions, 74 calls and zero missed planned steps. Gate processing took roughly 0.36 ms for the batch. See [reasons](actions.json) and [matrices](summary.json).



## Decision and limitations

Exclude. Agreement between retrievers cannot establish documentary sufficiency and the zero-new-raw-error condition failed.

This checks terminal decisions and dependency propagation only. Retrieval and native early termination are fixed. The static Phase 18H arm separately retrieves independent and dependent objectives without adaptive stopping. These observations do not establish independent legal validity or generalization. Reviewer adjudication and a sealed evaluation remain outstanding.

## Reproduction and verification

From the repository root with the project interpreter, use the following commands. Write fresh outputs only to new destinations.

```powershell
& $py -B reports/phase18f/gate.py
```

See the [cumulative regression record](../phase20d/checks/18f.log) and [integrity register](../phase20e/freeze.sha256). The checkpoints are cumulative retrospective checks. Hosted generation ran separately from local scoring.
