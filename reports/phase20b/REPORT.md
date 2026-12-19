# Phase 20B · Independent benchmark design

19 December 2026 · Development research

## Research objective, hypothesis and controls

[Prospective design and acceptance criteria](PLAN.md). The [research guide](../phase20e/GUIDE.md) defines the shared controls, metrics, archive paths and reproduction environment.

## Implementation, evaluation and observations

[Dataset specification](DATASET_CARD.md) extends the Phase 17D separation protocol. custody.py checks required fields, scope, family restrictions, graph order, group shape and lexical overlap. It computes a canonical SHA-256. No genuine cases were authored or inspected. Exact normalization can catch punctuation variants. A semantically equivalent restatement with different wording requires coordinator screening.

Approximate paired binary planning uses (z.975 + z.80)² times expected discordance divided by squared effect, with 10% attrition. At assumed 25% discordance, effects of 5, 10 and 15 points imply 873, 219 and 97 independent items. With two per family and correlation .3 the figures are 1134, 284 and 126. These are sensitivity scenarios, not a chosen sample. One local calculation, zero inference or acquisition cost.



## Decision and limitations

Require independent feasibility, sampling, clustering and power review. No sample or independent validation report is available.

The normal approximation omits uncertainty in nuisance parameters. Simulate the final stratified design with independent pilot estimates before selection. These observations do not establish independent legal validity or generalization. Reviewer adjudication and a sealed evaluation remain outstanding.

## Reproduction and verification

From the repository root with the project interpreter, use the following commands. Write fresh outputs only to new destinations.

```powershell
& $py -B reports/phase20b/custody.py
```

See the [cumulative regression record](../phase20d/checks/20b.log) and [integrity register](../phase20e/freeze.sha256). The checkpoints are cumulative retrospective checks. Hosted generation ran separately from local scoring.
