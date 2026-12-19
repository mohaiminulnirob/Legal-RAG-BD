# Development tables and figures

All entries describe exploratory work. Percentages for annotation-based metrics cannot establish legal correctness. See [definitions](GUIDE.md).

|Topic|Tables|Vector figures|
|---|---|---|
|System design|[Configuration](systems.json)|[Architecture](tables/architecture.svg) · [Execution](tables/workflow.svg)|
|36-question benchmark|[Original results](tables/retrieval.csv)|[Recall](tables/retrieval.svg)|
|Conventional and adaptive|[Budgets and latency](tables/budgets.csv)|[Comparison](tables/comparison.svg)|
|Component comparisons and sufficiency|[Combined metrics](tables/performance.csv) · [Frozen calls](../phase18c1/live/fixed.jsonl)|[Ablations](tables/ablation.svg) · [Coverage](tables/coverage.svg)|
|Costs|[Candidate totals and time](tables/performance.csv)|[Hits per 100 calls](tables/cost.svg)|
|Actions and errors|[Confusion counts](tables/matrices.csv)|[Candidate matrix](tables/confusion.svg) · [Errors](tables/failures.svg)|
|Missing facts|[Scripted cases](../phase18e/scripted.csv)|[Clarification](tables/clarification.svg)|
|Paired descriptive inference|[Intervals](../phase20d/contrasts.csv) · [Strata](../phase20d/categories.csv)|[Candidate by category](tables/categories.svg)|
|Hosted generation|[Technical outcomes](../phase19b/snapshot/technical.csv) · [Costs](../phase19b/snapshot/cost.json)|[Format checks](tables/generation.svg)|

No legal quality, reviewer agreement or confirmatory figures are available. See each phase report for denominators. In performance.csv ignore the superseded bounded arm and use adaptive in phase18d/corrected. Its planned and executed columns reflect the adaptive workflow. For static arms an unresolved assessment may coexist with a later executed step. The repeated control rows supply contrasts and are never independent replications.
