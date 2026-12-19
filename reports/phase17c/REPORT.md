# Phase 17C · Step-alignment sensitivity and benchmark review preparation

18 December 2026 · **Provisional offline analysis. Independent legal-domain review is pending.**

## Finding

Holding predictions, plans, retrieval and annotations fixed, changing the assignment of expected objectives to generated steps moved mean final step recall from **43.01% to 59.68%** under a generic-to-specific type rule and **52.69%** under an explicit wording rule. Conditioned accuracy moved from **26/55 to 35/55 and 32/55**, respectively. These are changes in what the evaluator credits. No answers improved during this study.

The observed query-versus-step recall difference was 80.13% minus 43.01%, or 37.12 percentage points. The type rule changes step recall by 16.67 points, about 45% of that numerical difference. The wording rule changes it by 9.68 points, about 26%. Query and step means weight issues and gold IDs differently. These fractions describe scale only. They cannot partition architecture and evaluation errors causally.

Raw prediction agreement stays **43/55 (78.18%)**. Relative to the 17-case difference between raw and conditioned accuracy, the rules close nine and six cases respectively, with five overlapping. Their effects cannot be added. An independently adjudicated estimate is unavailable. Analyst access to Phase 17B outcomes makes this a retrospective sensitivity study.

## Fixed-input comparison

| Configuration | Aligned / 62 | Mean recall | Mean precision | Step hits / 62 | Conditioned / 55 | Comparable / 49 |
|---|---:|---:|---:|---:|---:|---:|
| Exact type + occurrence | 39 (62.90%) | 43.01% | 8.66% | 28 (45.16%) | 26 (47.27%) | 26 (53.06%) |
| Compatible type | 51 (82.26%) | 59.68% | 11.83% | 39 (62.90%) | 35 (63.64%) | 35 (71.43%) |
| Explicit objective wording proxy | 45 (72.58%) | 52.69% | 10.22% | 34 (54.84%) | 32 (58.18%) | 32 (65.31%) |
| Independent semantic matching | Pending | — | — | — | — | — |
| Query union diagnostic | N/A | 75.00% | 14.01% | 48 (77.42%) | 40 (72.73%) | 40 (81.63%) |

[Unrounded metrics](export/metrics.csv) · [All 62 step comparisons](export/steps.csv) · [All 55 outcome comparisons](export/queries.csv) · [Confusion matrices](export/matrices.json)

### What was varied

1. **Exact.** For each occurrence of an expected type, assign the same occurrence in system order. Verify each assignment and attached ID set against Phase 16. Both alternative rules start from these locked pairs. This design isolates additions. It cannot fix a wrong existing match.
2. **Compatible.** When exactly one expected and one generated step remain, permit only expected legal_rule to generated offence or statutory_provision. These types can specialize a request for a general rule. Direction matters. No reverse, procedural, punishment or exception interchange is assumed. The assumption is intentionally broad. A generic objective may require conditions outside a provision lookup.
3. **Text.** Independently of the compatibility rule, limit additions to one-objective, one-step queries. The expected objective must literally request the legal rule or statutory provision relevant to the query. Require a final question explicitly asking “what/which offence” or “what/which provision” and the corresponding generated template for offence provisions or the referenced provision. This compares the task requested in the question and both objective texts. It misses paraphrases. It is a restricted lexical proxy for task equivalence, without any independent legal judgments. It does not certify that the provision or legal analysis was correct.
4. **Query pool.** Score each objective against the entire distinct final adaptive evidence union, even if no step corresponds. The same chunk may support multiple objectives. There is no one-to-one alignment, so coverage is undefined. Pooling bounds hit and recall for any assignment restricted to those final IDs. Precision and conditioned accuracy need not be maximal because of dilution and changed expected labels.

The [matching module](alignment.py) accepts only ordered local step IDs, issue types, objective strings and question text. It has no query-specific exceptions. The [driver](evaluate.py) constructs all mappings before scoring. No gold ID, rank, retrieved text, assessment, expected outcome or prediction enters a pairing decision. Prior knowledge of this pilot could still influence the selected rules. The two additions are individual sensitivity probes, not a trained matcher or a prespecified confirmatory test.

### Scoring and trace reconstruction

The verification chain runs [Phase 17B](../phase17b/REPORT.md) and [Phase 17A](../phase17a/REPORT.md), including the preserved 140-file manifest, benchmark hash and corrected comparison v1.1. Inputs cover 55 queries, 62 evidence-bearing expected steps, 60 planned steps and 74 adaptive calls. Generated objective strings are reconstructed from the protected [planner](../../src/reasoning/planner.py) templates by issue type. The comparison did not serialize that wording. No planner was rerun.

The trace omits separate final lists for 21 previously unpaired system steps. For each system step we use the last call as a **set**, checking that earlier returned IDs are subsets, final assessment counts agree, the final union agrees, and all 39 serialized matched sets agree exactly. This is consistent with the [merge implementation](../../src/reasoning/orchestrator.py). The additional sets are reconstructed, not directly logged. Attribution still inherits the evaluator's prefix-based call IDs, cross-checked against action order in Phase 17B.

For each expected step, recall divides distinct annotated hits by distinct annotated IDs, precision divides by the distinct assigned final set size, and hit indicates any overlap. Unassigned steps receive zeros. Macro means include all 62. Coverage counts assigned steps even when they miss. Final sets have no top-five truncation. Initial retrieval performance is unchanged.

When the raw target is answer, any gold-bearing step without a hit changes that target to uncertainty. Other labels remain fixed. Predictions never change. The six external clarification cases remain in the 55 and are excluded only for the comparable 49. All switches here restore answer targets for answer predictions. Conditioned uncertainty predicted as answer falls from 22 to 13 under compatibility, 16 under text, and eight under pooling. q038 remains the single conditioned answer predicted as uncertainty. No loss of previously correct decisions occurred on this sample. The score is endogenous to the target definition.

## Review of all 23 unmatched expected steps

Each group below has the same result within the group. “Yes” means the rule adds a pairing. “Pool hit” means at least one annotated ID was present somewhere, regardless of correspondence. E1, E2 denote expected step numbers. The 23 steps occur in 21 questions.

| Cases | Steps | Compatible | Text | Pool hit | Open question |
|---|---:|---|---|---|---|
| q004, q014, q020 | 3 | Yes | Yes | Yes | Does explicit offence identification satisfy the generic rule request? |
| q006, q017 | 2 | Yes | Yes | Yes | Is identifying the requested provision sufficient? |
| q012 | 1 | No | Yes | Yes | Is an explicit offence definition equivalent to a statutory provision objective? |
| q007, q046 | 2 | Yes | No | Yes | Does an offence step address shared or distributed liability? |
| q025, q026 | 2 | Yes | No | Yes | Does provision lookup address the requested civil doctrine? |
| q048, q054 | 2 | Yes | No | Yes | Are compensation and formation conditions covered? Both targets remain clarification. |
| q003 | 1 | Yes | No | No | A broader label pairing alone cannot recover the missing annotated ID. |
| q028 | 1 | No | No | Yes | Review compensation wording versus the punishment label. |
| q030, q044 | 2 | No | No | Yes | Does a procedural step capture the required proof or confession rule? |
| q035 | 1 | No | No | Yes | Distinguish cognizance procedure from an offence definition. |
| q043 E1, E2 | 2 | No | No | No | Competency and consent may require separate treatment. The sole provision step already pairs with E3. |
| q045 E1 | 1 | No | No | No | General police-confession objective absent from returned IDs. |
| q045 E2 | 1 | No | No | Yes | Discovery ID appeared in the sole procedural call. Two objectives compete for one step. |
| q047 E2 | 1 | No | No | Yes | The sole procedural step pairs to E1 but hits E2. A different pairing cannot cover both. |
| q051 E2 | 1 | No | No | Yes | The only provision step pairs to E1. A procedural call contains both gold IDs. Reassignment requires an objective judgment. |

Thus 19 of the 23 had pooled hits. Compatibility recovers 11 of those hits and adds one zero-hit pair. Two recovered hits belong to clarification targets, explaining the nine outcome changes. Text recovers six hits and changes six targets. The 20th pooled gain relative to exact scoring is q051 E1, which already had a type match. q051 remains originally uncertain. No other original match is rescored by the one-to-one rules.

**Residual limitations.** Fourteen steps still lack any annotated hit in the pool, including ten with exact matches. The score cannot resolve incomplete annotation, absent retrieval, alternative valid evidence or insufficient facts. Even under pooling the eight remaining uncertainty-to-answer cases are q003, q022, q031, q032, q043, q045, q047 and q051. q045 and q051 were originally uncertain. The benchmark is small, not held out and includes related scenarios. A pooled or compatible score must not replace Phase 16.

## Review package and provenance

Start with [reviewer instructions](REVIEW.md). Distribute [A objectives](export/A_objectives.html) and [A response form](export/A_form.csv) separately from [B evidence](export/B_evidence.html) and [B response form](export/B_form.csv). The two static pages contain all questions and the second includes baseline lists, ordered adaptive calls, annotated and final evidence plus a linked library of 274 distinct local sections with source references and footnotes. The review forms are blank. This report must stay outside the masked round.

The [package builder](package.py) compared selected evidence fields between both protected corpus files. Two section_id fields differ despite equal section text. For act_act-print-11_section_0342 the original label is 342 and v2 is 300 (Exception 1). For act_act-print-11_section_0343 the labels are 343 and 301. Both versions are shown in B. Affected questions include q002, q003, q005, q041 and q052. The first ID is annotated in q041 and q052. Neither change affects ID scoring. Verify metadata and applicability independently before relying on legal citations.

## Reproduction and Phase 17D recommendation

Run from the project root in the repaired Python 3.13 environment.

```powershell
.\.venv\Scripts\python.exe -B reports/phase17c/evaluate.py
.\.venv\Scripts\python.exe -B -m unittest discover -s reports/phase17c -v
.\.venv\Scripts\python.exe -B -m unittest discover -s reports/phase17b -v
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
```

Default evaluation verifies byte-for-byte exports in memory. In a separate workspace copy without the Phase 17C export directory, --create builds it exclusively. The script requires both local protected corpora. [Regression log](regression.log) covers the 103 original and eight Phase 17B tests. [Eight additional tests](test_alignment.py) cover mapping constraints, evidence exclusion, scoring, frozen counts, linked sections and separation of review stages.

**Phase 17D should begin with independent adjudication.** Freeze the review rubric, complete masked A for all 62 objectives and three scope cases, record agreement and lock a versioned mapping before opening B. Assess alternative evidence, the two metadata discrepancies and unresolved facts separately. Recalculate paired gains and losses against the exact control using the adjudicated map, retaining ambiguous steps in the denominator and reporting a separate sensitivity range. Pre-register held-out replication with scenario families grouped. Only then decide whether an architecture experiment is warranted. Prioritize repeated objectives if reviewers confirm genuine omissions, or retrieval diagnostics if aligned misses persist. Do not select a rule from pilot scores alone.
