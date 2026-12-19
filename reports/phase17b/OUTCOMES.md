# Outcome discrepancies and controls

[Return to the report](REPORT.md) · [Query ledger](export/queries.csv) · [Decision and assessment traces](export/plans.csv)

## Scoring and matrices

All 55 predictions come from terminal states in the [comparison evaluator](../../src/evaluation/reasoning_comparison.py). The 48 completed paths map to answer, four uncertainty acknowledgments to uncertainty, and three empty plans to out_of_scope. No clarification or stop prediction occurred. This is decision scoring. No generated answer was assessed.

Raw targets use the pilot annotations. Conditioned targets switch answer to uncertainty if any gold-bearing expected step lacks at least one own-step final hit, including unmatched steps. Supplying all annotated IDs is unnecessary. Comparable scoring applies the same condition and omits the six externally dependent clarification cases. Rows below are expected labels, columns predictions. The omitted stop row and column are all zero.

| Target set | Expected | Answer | Uncertainty | Clarify | Out of scope |
|---|---|---:|---:|---:|---:|
| Raw | Answer | 40 | 4 | 0 | 0 |
| Raw | Uncertainty | 2 | 0 | 0 | 0 |
| Raw | Clarify | 6 | 0 | 0 | 0 |
| Raw | Out of scope | 0 | 0 | 0 | 3 |
| Conditioned | Answer | 20 | 1 | 0 | 0 |
| Conditioned | Uncertainty | 22 | 3 | 0 | 0 |
| Conditioned | Clarify | 6 | 0 | 0 | 0 |
| Conditioned | Out of scope | 0 | 0 | 0 | 3 |
| Comparable | Answer | 20 | 1 | 0 | 0 |
| Comparable | Uncertainty | 22 | 3 | 0 | 0 |
| Comparable | Clarify (excluded) | 0 | 0 | 0 | 0 |
| Comparable | Out of scope | 0 | 0 | 0 | 3 |

Raw accuracy is **43/55 (78.18%)**, conditioned **26/55 (47.27%)**, comparable **26/49 (53.06%)**. The paired partition is 23 correct under both, 20 raw only, three conditioned only, and nine neither, of which six are external. The CSV separates external_facts from the other three neither cases. Twenty of 44 annotated answers lose credit and three gain credit. Of these 23 changed targets, 17 have query-level hits and 17 have an unmatched expected step. These are different sets. For example q037 has a query hit with both steps matched, while q003 lacks both a match and a hit.

## All 22 conditioned uncertainty → answer cases

All final planned assessments in these queries were supported and continued. The following groups are disjoint. Counts describe the first observable discrepancy, without asserting a single root cause.

| Cases | N | Evidence and interpretation |
|---|---:|---|
| q004, q006, q007, q012, q014, q017, q020, q025, q026, q028, q030, q035, q044, q046 | 14 | One expected step and one different system type. The annotation ID appears in final evidence and the assessment's relevant IDs. The label mismatch alone removes own-step credit. Semantic adequacy needs review. |
| q003 | 1 | legal_rule versus offence and no annotated hit. Alignment and returned evidence both differ. |
| q022, q031, q032 | 3 | All expected steps aligned. No gold returned. The matching assessments retained 5, 5 and 2 other relevant IDs respectively. These are the clearest isolated examples of a gap between the support rule and the gold set. q031's baseline retrieved the ID. |
| q043 | 1 | Three expected objectives versus one provision step. Two legal_rule steps unmatched, third aligned. All miss, while five IDs support the plan's single assessment. |
| q047 | 1 | Two procedural requests versus one step. The single returned list covers the second objective only, yet occurrence matching assigns it to the first. Both expected steps miss. |
| q045 | 1 | Original uncertainty, unchanged. Both expected provision steps unmatched. A procedural call hits the discovery objective at rank 5. The annotation cites unresolved statement and discovery facts. |
| q051 | 1 | Original uncertainty, unchanged. Procedural and provision calls collectively retrieve both annotated IDs. The procedural call contains the first at rank 5 and the second at rank 1. The provision call contains only the second at rank 1. The annotation requires unresolved circumstances to be considered. |

The first five rows account for 20 label switches. q045 and q051 remain uncertainty even if evidence were complete under the scorer. Their rationales concern facts. Document support alone cannot identify whether those factual conditions hold. No trace demonstrates that the system represented those specific gaps. Their related wording also limits generalization.

## All four uncertainty predictions

* **q038**, the only conditioned answer → uncertainty. Both aligned steps hit the same annotated chunk, act_act-print-11_section_0351. Punishment retrieved it at ranks 3, 6 and 4 over three calls. The final assessment had 15 records, no relevant IDs, an ambiguous punishment cue and missing punishment_provision. Two retries led to evidence_insufficient. The evaluator credits an ID hit even when the type rule cannot establish the requirement. Reviewer inspection must distinguish a conservative assessment from an insufficient gold label.
* **q019, q037 and q042** are the three conditioned-only successes. Each was an annotated answer and lacked the punishment gold across every call. All ended on the same ambiguous punishment requirement after two retries. q019 had no query hit. q037 and q042 had offence hits. These are scoring reversals despite identical predictions across scoring definitions.

## Six external clarification cases

All six annotations require external facts that the run did not supply. All planned steps concluded supported, no clarification targets were selected, and each prediction was answer. The following are benchmark requests, with no determination that the requested facts are legally sufficient.

| Query | Missing information recorded by the pilot | Evidence pattern |
|---|---|---|
| q039 | Intent or knowledge | Partial offence hit |
| q041 | Sequence, events and exception conditions | Both steps hit after an offence retry |
| q048 | Contract terms, loss and causation | Provision hit for unmatched general rule |
| q052 | Cause of death, mental state and circumstances | Two of three offence IDs |
| q053 | Initiation of force, immediacy and response | Both aligned steps miss |
| q054 | Terms, competence, consideration, object and consent | One of three IDs on a different type |

The [comparison runner](../../src/evaluation/reasoning_comparison.py) passes the query without oracle missing facts. The [orchestrator](../../src/reasoning/orchestrator.py) accepts a separate missing_user_facts mapping. The [decision policy](../../src/reasoning/next_action.py#L97) prioritizes populated missing facts. Its behavior given those six external inputs was never measured here. Keep the observed absence of clarifications separate from any claim that the branch ignored supplied facts.

## Sufficiency versus policy

| Matched final status | Own hit | Own miss |
|---|---:|---:|
| Supported | 27 | 8 |
| Uncertain | 1 | 3 |

Of 27 supported hits, 26 had a matching ID among those the assessor marked relevant. q033 is a useful control. It retrieved gold initially and on retry, moved from unsupported to supported, and credited another ID. q001 had a supported relevant hit and continued. q040 is a successful single offence case. The three empty plans q049, q050 and q055 correctly map to out of scope. The ledger includes the other agreements.

The eight supported misses are q022, q031, q032, q043, q047, q051 and both q053 steps. The [sufficiency check](../../src/reasoning/sufficiency.py#L186) tests required evidence types and ambiguity on system steps. It does not inspect benchmark IDs. All 21 extra plan steps ended supported. A hit, a type match and sufficient support for a legal conclusion are distinct tests.

The 74 decisions comprised 56 supported continuations, eight uncertain retries, five partial retries, one unsupported retry and four uncertain terminations. All four terminal uncertain assessments flagged requires_clarification, but the policy tests explicit missing facts before handling uncertain document evidence. The flag alone does not populate the missing fact list. Nothing in these records establishes that a different action was legally required. The archived failure_stage is a broad evaluator heuristic, preserved separately from our observation tags.
