# Independent legal review · coordinator runbook

No assessments are supplied. Use two independent Bangladesh-law reviewers and a distinct adjudicator. Before distribution record institutional permission, consent, scope date, qualifications, conflicts, prior exposure, assignments and confidentiality terms. Store codes separately from identities. Keep each submission, its receipt date and signed SHA-256 privately. Never give reviewers the workspace, manifest, system scores, allocation key or each other's work. Use UTF-8 CSV with formula evaluation disabled. Correct invalid submissions through the author, retaining every version.

## Release order

1. **Independent facts.** Send only [questions.json](questions.json) and a blank [facts.csv](facts.csv). Each reviewer completes 55 rows without evidence, reference outcomes, system prompts or other plans. Lock both before showing any proposed questions.
2. **Stage A.** Assign separate masked review rounds for original and candidate plans, preferably to separate panels. Supply the [instructions](../phase17c/REVIEW.md), a separate blank [65-row form](../phase17c/export/A_form.csv) per plan, and only the appropriate [original objectives](../phase17c/export/A_objectives.html) or [candidate objectives](../phase20a/A.json). The short candidate worksheet omits three scope rows and must not be used for final intake. Write independent issues before linking steps. Use equivalent, partial, different, missing or ambiguous. Only equivalent takes a valid, unrepeated system ID. Use scope_in, scope_out or scope_uncertain on scope rows. Confidence low, medium or high. Review every row and document omitted or extra issues. Never transfer links between plans.
3. **Stage B.** Only after both A mappings are adjudicated, signed and locked, distribute the [original evidence](../phase17c/export/B_evidence.html) or [candidate evidence](../phase20a/B.json) with separate blank [B forms](../phase17c/export/B_form.csv). Review current statutory text and amendments, alternatives, exceptions, support by step, factual gaps and response labels. Record dated authorities. Use adequate, partial, inadequate or uncertain and answer, clarify, uncertainty or out_of_scope. Require reasons for all adjudications. Flag both [section-label disputes](../phase17d/CORPUS.md). Candidate B includes supplemental treatment and fact diagnostics, so collect independent fact judgments and objective judgments first. Never reopen A in response to observed evidence.
4. **Prompt targeting.** After independent fact locks, release [targeting.json](targeting.json) with [targeting.csv](targeting.csv) and the question list. An empty string means no proposed question. Do not identify reference cases.
5. **Blinded answers.** Keep separate from objective and evidence scoring. Use [the rubric](../phase19a/RUBRIC.md) and [19C instructions](../phase19c/REVIEW.md). Only Phase 19B currently has historical outputs. From reports/phase19b/snapshot/restricted give each reviewer their own A or B folder containing answers.jsonl and form.csv. Never provide PRIVATE.json. There are 120 nonempty outputs per reviewer including technically rejected text. Empty and missing outputs remain in denominator reports. No reviewer is to use the answers as advice. For a later 19C snapshot use its private folder and newly randomized codes, never 19B assignments. If recognition of a system or duplicate is possible, log masking limitations.

## Missing-fact fields

Use one pseudonymous reviewer code per file, ISO date and the existing IDs. Complete every field, using an explicit none or not applicable with reason for nonapplicable text. Mark action answer, clarify, uncertainty or out_of_scope. Materiality is necessary if the missing information is indispensable to the requested conclusion, conditional if bounded general information remains possible, none if no material fact is missing, uncertain if unresolved, or out_of_scope. Separate given facts from absent, ambiguous or contradicted facts. Record a minimal neutral question, dated legal basis and reasons. For targeting use adequate, partial, unnecessary, missed, appropriate_silence or uncertain. Identify redundant requests and omitted facts. Do not infer facts from the statute.

## Private validation commands

Run from the repository root. Use a restricted existing folder outside the repository. Set REVIEW_DIR privately. Stop on any nonzero exit. Preserve stdout from candidate.py privately as its report includes disagreement text.

```powershell
$py = '.\.venv\Scripts\python.exe'
$d = $env:REVIEW_DIR
if (-not $d -or -not (Test-Path -LiteralPath $d -PathType Container)) { throw 'Private REVIEW_DIR required' }
$f = 'reports/resume19c/coordinate.py'
& $py -B $f facts "$d/facts-L.csv" --out "$d/facts-intake.json"
& $py -B $f facts "$d/facts-L.csv" "$d/facts-R.csv" --out "$d/facts-pre.json"
& $py -B $f facts "$d/facts-L.csv" "$d/facts-R.csv" "$d/facts-final.csv" --out "$d/facts-release.json"
```

Repeat those three operations for targeting after its release, replacing facts throughout. Require distinct codes and a dated adjudication after intake. Do not run later commands before completing earlier human steps.

For the **original** plan use the [exact import, compare, pin and freeze commands](../phase17d/WORKFLOW.md). For the **candidate**, independent A comparison and release use the following. The freeze adapter takes two genuine reviews and a third complete adjudicated CSV. Archive the returned digest in a separate signed register.

```powershell
$c = 'reports/phase20a/candidate.py'
$r = 'reports/phase20a/freeze.py'
& $py -B $c A "$d/CA-L.csv" "$d/CA-R.csv"
& $py -B $r A "$d/CA.json" 1.0.0 "$d/CA-L.csv" "$d/CA-R.csv" "$d/CA-final.csv"
```

At B intake, authenticate the candidate A digest from the external signed register first. Only the freeze adapter enforces the parent pin. The comparison tool alone cannot enforce masking.

```powershell
$pin = $env:CANDIDATE_A_SHA256
if ((Get-FileHash -LiteralPath "$d/CA.json" -Algorithm SHA256).Hash -ne $pin) { throw 'Candidate A digest mismatch' }
& $py -B $c B "$d/CB-L.csv" "$d/CB-R.csv"
& $py -B $r B "$d/CB.json" "$d/CA.json" $pin "$d/CA-L.csv" "$d/CA-R.csv" "$d/CA-final.csv" 1.0.0 "$d/CB-L.csv" "$d/CB-R.csv" "$d/CB-final.csv"
& $py -B $r score "$d/CA-sensitivity.json" "$d/CA.json" $pin "$d/CA-L.csv" "$d/CA-R.csv" "$d/CA-final.csv"
```

Score only after both releases. This changes mapping alone. Reviewed evidence corrections require a separate release. Validate the historical blinded answer pair with reviewer A first and B second.

```powershell
& $py -B reports/phase19a/ratings.py reports/phase19b/snapshot/restricted "$d/answers-A.csv" "$d/answers-B.csv" "$d/answer-agreement.json"
```

Record agreement **before** adjudication. Use counts, raw agreement and Cohen kappa for categorical fields, exact and link F1/Jaccard for mappings, linear weighted kappa for ordinal ratings and report missingness. Undefined agreement remains undefined. For every conflicting or uncertain row and any critical error, the adjudicator verifies the underlying authority, records a reason and retains unresolved status where needed. Check unanimous judgments too. Keep original decisions, adjudicated results and dissent separate. Do not use adjudicated responses to improve development outputs.
