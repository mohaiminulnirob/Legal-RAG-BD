# Phase 18A · exploratory planner design

## Question

Does allowing distinct same-type objectives improve complete issue coverage and own-step evidence retrieval on the existing pilot? An increase in type matches without additional evidence is insufficient. The paired unit is a development question. Past inspection of q043, q045, q047 and q051 motivated the domains. There is no blind generalization claim or independent legal judgment.

## Intervention

[experimental.py](experimental.py) accepts only the existing deterministic QueryAnalysis. It first builds the original plan. Unknown, empty, offence, punishment and exception plans are left intact. Eligible procedural, statutory and general-rule plans can be replaced when multiple facets from exactly one supported family are detected. There is no query ID, expected objective, result, gold section, lookup by example or benchmark import in the planner.

| Family | Triggered objectives | Requirement and order |
|---|---|---|
| Agreement | Capacity, assent, lawful exchange, optional formation synthesis | Separate general rules for explicit facets. With two or more facets and a broad validity or requirements cue, statutory formation follows and depends on those facets. |
| Statements to investigators | Restrictions on proof, discovery, inducement | Separate statutory texts. Discovery follows and depends on statement restrictions. Voluntariness is a separate check. |
| Custody | Arrest authority, continued detention, release | Separate procedural rules, without assuming that the initial arrest determines subsequent procedural obligations. |

Each specification gives a natural-language evidence need in the objective, a search prefix and an existing machine requirement code. Same-type steps share a code because the unchanged checker rejects new codes. The description guides retrieval but is not a new sufficiency predicate. All queries retain the normalized original question. Ordered facet names prevent repeated cues from creating duplicate objectives. IDs are sequential and dependencies point backward. Fewer than two or more than six distinct objectives, competing families and unsupported patterns fall back to the control. Current rules generate at most four steps. These English cue lists are deliberately limited. Replacement can drop unrelated facets within eligible plans. Dependencies are metadata and order constraints. The existing orchestrator advances only on continue and may terminate before later checks. No new evidence transfer or missing-fact mechanism was introduced.

## Run protocol

Use the repaired environment, frozen Phase 16 pilot and default Phase 14 assets. From the repository root run:

```powershell
.\.venv\Scripts\python.exe -B reports/phase18a/run.py reports/phase18a/replication
.\.venv\Scripts\python.exe -B reports/phase18a/compare.py reports/phase18a/replication
```

Use a new directory for each replication. [run.py](run.py) verifies the benchmark, BM25 and disposable Chroma copy against the Phase 17A manifest. BM25 is loaded read-only. The child exits before temporary Chroma cleanup. Network model loading and telemetry are disabled. The same warmed CPU model and indexes serve both arms. Each arm executes its own searches. Pair order alternates, control first on odd positions. No answer or analysis LLM, user facts, human ratings or held-out examples. Each planner receives the same deterministic analysis, then the same fresh ExecutionState.start and orchestrate(state=...) path, including the latter's repeated analysis. Compare the fresh control against Phase 16 to detect drift.

Keep Hybrid RRF, top five from candidate depth 20, two allowed retries with existing expansion, one clarification attempt and all existing downstream decisions. This holds per-call settings fixed. A fixed total budget would require a change to scheduling or truncation. We therefore report the realized resource difference and do not interpret an extra-call gain as an equal-budget result. One paired pass measures descriptive elapsed cost only. It excludes imports, warmup, index copying and output serialization. No timing inference or architectural promotion.

## Readouts

Use the unchanged Phase 17C exact occurrence matcher and its directional compatibility extension. Freeze assignments before looking up annotations for scoring. Count full assignment of expected steps on gold-bearing queries, all matched steps actually reached, all having own hits, duplicates by normalized objective and retrieval text, and unpaired system steps as candidates for unnecessary work. None proves semantic equivalence or redundancy. Distinguish a missing plan from an unexecuted planned step. Score first-call and final coverage, query unions, decisions and cost with the Phase 16 denominators. Preserve paired changes, including losses and unchanged plans. No model selection on this pass.
