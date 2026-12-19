# Phase 17A verification and proposed Phase 17B plan

18 December 2026 | Starting commit `c4f6a9b67e6f4c0fc097dc9e656677221ace2fba`

## Environment and preservation

The copied Windows environment referenced a missing interpreter under a different account and a previous workspace drive. Its configuration recorded Python 3.13.15. I backed up the configuration and launchers inside the ignored environment as `pyvenv.cfg.original` and `Scripts.original`, then ran `python -m venv --without-pip .venv` in place using installed 64-bit CPython 3.13.5. This reused installed packages and pip. It is not a fresh-install recipe. No dependency upgrades or downloads were needed.

The pip launcher resolves locally (25.1.1). Console launchers reference the current interpreter. All 105 pins matched installed distribution metadata, with pip the additional distribution. pip check passed. Isolated imports succeeded for rank_bm25, chromadb, openai, sentence_transformers and torch (runtime 2.14.0+cpu). The [offline log](tests.log) records 103 passes in 13.967 seconds, exit 0.

The [pre-repair SHA-256 manifest](baseline.sha256) covers 140 files across src, tests, requirements, processed data, both Chroma directories and the full benchmark tree, excluding bytecode. The [independent audit](verify.py) checked all 140 unchanged, including both Phase 16 outputs and the Phase 8 and 14 implementations. The manifest detects changes to listed files. It does not archive ignored data, raw inputs, model caches or credentials. Git required a command-scoped safe.directory exception because of Windows ownership. No global setting changed. Git also warned of potential LF to CRLF conversion. Preserve bytes when comparing hashes.

Recheck from the repository root in PowerShell.

```powershell
$env:HF_HUB_OFFLINE = '1'
$env:TRANSFORMERS_OFFLINE = '1'
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -c "from pathlib import Path; from importlib.metadata import version; pins=dict(line.split('==') for line in Path('requirements.txt').read_text(encoding='utf-8-sig').splitlines()); assert len(pins)==105 and all(version(k)==v for k,v in pins.items())"
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
.\.venv\Scripts\python.exe reports/phase17a/verify.py
```

## Corrected Phase 16 audit

[Comparison v1.1](../../data/benchmark/reasoning/results/phase16_comparison_corrected.json) is complete for 55/55 queries. Its benchmark SHA-256 matches [pilot 1.0.1](../../data/benchmark/reasoning_queries.json). The audit independently recalculated scores from stored IDs, annotations, plan metadata, actions and terminal states. All saved metric aggregates, confusion matrices, category counts and failure groupings agreed. No retrieval or LLM run was performed. The comparison CLI defaults to writing the corrected result. Future replication should use a separate output and copies of indexes. The historical run lacks full model, index and runtime fingerprints. Today's hashes cannot prove historical identity.

### Evidence and cost

Each query uses the union of annotated chunk IDs. Initial ranking removes duplicates in order, then takes five. Recall divides hits by gold count, precision divides by five even for short lists, and hit indicates any overlap. Final coverage uses the distinct IDs attached after retries across all steps and divides precision by the actual unique set size (zero for empty). Means weight each gold-bearing query or expected step equally. Three queries without gold are excluded from evidence means only.

| Measure | N | Recall | Precision | Hit |
|---|---:|---:|---:|---:|
| Phase 8 top five | 52 | 75.96% | 17.69% | 80.77% |
| Phase 14 first call top five | 52 | 78.53% | 18.08% | 86.54% |
| Phase 14 final union | 52 | 80.13% | 16.59% | 86.54% |
| Expected step first call top five | 62 | 41.40% | 9.03% | 43.55% |
| Expected step final set | 62 | 43.01% | 8.66% | 45.16% |

The old status described 62 matched steps. Only 39 matched by issue type and occurrence order. The other 23 contributed zeros. Extra system steps can contribute to query coverage. The evaluator attributes calls by retrieval-query prefix. All 74 calls have a step ID, but ambiguous prefixes and semantic equivalence cannot be ruled out. The saved query union is the source for final query scoring because the export lacks separate final lists for every extra system step.

| System | Calls | Calls/query | Returned | Sum of per-query unique counts | Mean unique/query | Distinct IDs across run |
|---|---:|---:|---:|---:|---:|---:|
| Baseline | 55 | 1 | 275 | 275 | 5 | 176 |
| Adaptive | 74 | 1.345 | 465 | 337 | 6.127 | 205 |

Costs include all 55 queries. Adaptive calls used 5/20 (60), 10/40 (9) and 15/60 (5) for return limit/candidate pool. All 52 first calls used 5/20. Counts measure retrieval volume only.

### Outcome accuracy

The evaluator maps no steps to out_of_scope, awaiting clarification to clarify, acknowledged uncertainty to uncertainty and stopped to stop. Otherwise a selected clarification yields clarify and the fallback is answer. The saved predictions comprise 48 answer, four uncertainty and three out_of_scope. These are decisions. Generated answers and Phase 8 outcome quality were never scored.

| JSON metric | Target | Correct |
|---|---|---:|
| adaptive_outcome_accuracy_vs_annotations | Original annotation | 43/55 (78.18%) |
| adaptive_outcome_accuracy | Evidence-conditioned expectation | 26/55 (47.27%) |
| adaptive_outcome_accuracy_information_comparable | Same conditioned expectation excluding six external clarification cases | 26/49 (53.06%) |

The archived limitations text and prior status understate the condition. For an annotated answer with gold-bearing steps, **each such step needs at least one of its own gold IDs in its own final evidence**. Any miss, including an unmatched step, changes the scoring target to uncertainty. Finding one gold ID anywhere in the query can still fail this test. Full recall within every step is unnecessary.

Of 44 answer annotations, 23 switched target. Seventeen of those had some query-level gold overlap and six had none. Twenty answer predictions lost credit and three uncertainty predictions gained credit, giving 43 - 20 + 3 = 26. Six annotated clarification cases required external facts unavailable to the system. All six predicted answer. Their exclusion changes only the denominator. This subset does not guarantee comparability on other dimensions.

| Expected label | Raw predictions (answer / uncertainty / out of scope) | Conditioned predictions (same order) |
|---|---:|---:|
| answer | 40 / 4 / 0 | 20 / 1 / 0 |
| uncertainty | 2 / 0 / 0 | 22 / 3 / 0 |
| clarify | 6 / 0 / 0 | 6 / 0 / 0 |
| out of scope | 0 / 0 / 3 | 0 / 0 / 3 |

The saved failure groups include successes. Expected-outcome groups use raw labels while failure stages use conditioned mismatches. Stage assignment follows a priority rule for missing plans, external clarification, predicted uncertainty and remaining mismatches. These labels are hypotheses. Conditioning depends on the system's own retrieval and alignment, so the score alone cannot establish legal correctness or isolate policy quality.

## Phase 17B proposal only

1. **Review and freeze.** Obtain independent legal-domain review of the 55 scenarios, required facts, step dependencies and evidence alternatives per PROJECT_STATUS.md. Record disagreements and proposed corrections in a separate review ledger keyed by query and step. Preserve pilot labels. Require sign-off before analysis and version any future revised benchmark separately.
2. **Build a read-only trace export.** Validate manifest, version, completion and query IDs. Write new query, step and call tables under a new run directory. Include both targets, predicted action, observability, plan order, gold IDs, returned ranks, final evidence, available assessments and retry settings. Mark unavailable intermediate states explicitly. Reject overwrites.
3. **Reconcile outcomes.** Rebuild both matrices and the 49-case subset. Partition all queries into correct under both, raw only, conditioned only and neither. Review the 23 changed targets separately from the 23 unmatched steps. Link by ID before asserting overlap. Keep the six external cases separate from observable clarification errors.
4. **Localize evidence failures.** Compare expected and planned issues, missing and extra steps, repeated issue ordering and call attribution. For each miss distinguish no match, no call, gold elsewhere, gold absent everywhere, and evidence lost or recovered after retry. Report matched-only diagnostics alongside frozen denominators. Compare initial baseline and adaptive hits on paired IDs. Separate volume from evidence gains.
5. **Review decisions.** Trace the 22 answers against conditioned uncertainty and the reverse case through final assessments, missing requirements and selected actions. Include successful controls. Record primary and contributing causes, supporting trace references, confidence and reviewer disagreements. Allow unknown when logs cannot establish causation. Avoid treating a missing annotation hit as proof of a legally incorrect answer.
6. **Validate and hand off.** Add separate analysis tests for duplicate IDs, empty gold, unmatched steps, cross-step hits, retries, missing facts and mixed outcomes. Require 55 queries, 62 expected steps, 74 calls, exact confusion counts, reconciled denominators, deterministic exports, original tests passing and unchanged hashes. Deliver a case ledger, category tables with counts, limitations and ranked hypotheses for later controlled ablations. Stop before changing retrieval, policy, annotations or running ablations.

The pilot lacks independent review and a held-out sample. Any future claim about legal answer quality requires separate blinded assessment.
