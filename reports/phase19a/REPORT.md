# Phase 19A · Answer evaluation infrastructure

19 December 2026 · Development research

## Research objective, hypothesis and controls

[Prospective design and acceptance criteria](PLAN.md). The [research guide](../phase20e/GUIDE.md) defines the shared controls, metrics, archive paths and reproduction environment.

## Implementation, evaluation and observations

[Common validator](answers.py) and [rubric](RUBRIC.md) define the pre-generation format and 12 ordinal dimensions. Common model, JSON fields, quote keys, exact excerpt matching, renderer labels and limitations apply to all grounded systems. Free prose references and directive patterns cause rejection. No automatic repair. Host completions remain archived for audit. Native adaptive evidence is selected by latest positive IDs. Conventional uses the top five. A fourth diagnostic arm requests ungrounded information. The question, terminal status and sources form the prompt.

Unit checks accept an exact quoted source fixture and reject four invalid variants including an invented ID, missing support, free reference and fabricated quote. This was a local test with zero hosted calls. Cases involving wrong statutory metadata or a real quote attached to an unrelated proposition still need review.



## Decision and limitations

Use as a technical screen and randomized review interface only. Blinded agreement and legal adequacy require independent reviewers.

A validator may reject genuine section names or miss implicit references. Only the generated reference list is constrained to supplied metadata. These observations do not establish independent legal validity or generalization. Reviewer adjudication and a sealed evaluation remain outstanding.

## Reproduction and verification

From the repository root with the project interpreter, use the following commands. Write fresh outputs only to new destinations.

```powershell
& $py -B -m unittest discover -s reports/phase19a
```

See the [cumulative regression record](../phase20d/checks/19a.log) and [integrity register](../phase20e/freeze.sha256). The checkpoints are cumulative retrospective checks. Hosted generation ran separately from local scoring.
