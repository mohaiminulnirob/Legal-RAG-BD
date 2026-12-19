# Coordinator handover | No assessments received

## Assign people and separate information

The supervisor records ethics, data-use rights, consent, retention, confidentiality, scope date and permissions before distribution. Recruit two independent reviewers with documented Bangladesh statutory research competence in the relevant criminal, civil, evidence and procedural domains, English proficiency and ability to verify amendments and pinpoints. Assign a distinct qualified adjudicator. Record conflicts, exposure, credentials, scope and dates privately. Use separate panels or masked rounds so nobody sees both systems before lock. Keep the developer, coordinator and independent benchmark custodian roles distinct.

The coordinator gives each person only their assigned materials below. Retain immutable original submissions, pseudonymous codes, dates, versions and signed SHA-256 receipts outside the workspace. Disable spreadsheet formula evaluation. Check UTF-8, exact headers, row keys, dates and vocabulary against the [intake rules](../phase17d/WORKFLOW.md). Return invalid sheets to their author. Keep all repository templates blank. Never supply reference results, masks or the workspace.

|Order|Materials under reports/|Required work and release condition|
|---|---|---|
|1 · Facts|resume19c/questions.json and facts.csv|55 questions alone. Separate supplied, absent, ambiguous and contradicted facts. Record necessity, conditionality, minimal question, action and dated basis. Lock both reviews before proposed prompts.|
|2 · A|phase17c/export/A_objectives.html for original or phase20a/A.json for candidate. Each gets a new copy of phase17c/export/A_form.csv.|[Instructions](../phase17c/REVIEW.md). Elicit independent issues first. Review all 62 objectives and three scope controls. Only equivalent can link to one unused local ID. Retain partial, different, missing and ambiguous judgments. Candidate A.csv omits scope rows. Freeze separate mappings before B.|
|3 · B|phase17c/export/B_evidence.html or phase20a/B.json plus distinct copies of phase17c/export/B_form.csv|55 rows each. Assess support per step, alternative authorities, exceptions, evidence sufficiency, missing facts and justified decision. Lock facts and A first. B cannot retroactively change A.|
|4 · Targeting|resume19c/questions.json, targeting.json and targeting.csv|Use the [controlled vocabulary](../resume19c/COORDINATOR.md). Judge unnecessary, partial, missed or suitable questions and silence after independent fact review.|
|5 · Answers|phase19b/snapshot/restricted, hosted19c/pilot_snapshot/private, phase19c2/pilot_snapshot/private|Give only A or B subfolder per assignment. Respectively 120, 16 and 22 items each. Never release PRIVATE.json. Use answers.jsonl, form.csv and span_index.jsonl where present. Keep duplicates and rejected text, log recognition, never infer missing text.|

## Corpus and legal assessment

For every cited authority record official publication, date checked, effective scope, amendments, repeal, language, exact text and boundaries, exceptions, footnotes, and relevant alternative provisions. Reconcile with raw, processed and indexed metadata by chunk ID. The [existing source investigation](../phase17d/CORPUS.md) flags act_act-print-11_section_0342 (original 342, v2 first exception label but possible section 300 Exceptions 1–5) and _0343 (original 343, v2 301). Verify the entire body and individual pinpoints. Preserve dissent. Issue corrections only in separately approved versioned data with an impact log. Do not rewrite benchmark history.

Use the [12-dimension rubric](../phase19a/RUBRIC.md) and [supplement](../phase19c/REVIEW.md). Record 0, 1, 2 or justified NA, critical errors and rationale. Distinguish exact extraction from entailment, factual application and legal adequacy. No reviews or agreement scores exist yet.

## Commands after authenticated submissions

From the project root use an existing private REVIEW_DIR. Commands below are individual steps separated by human locks. Check $LASTEXITCODE after every invocation and stop on failure. Keep candidate console output private. Never attest before genuine review and sign-off. Names identify private copies, not repository templates.

```powershell
$py = '.\.venv\Scripts\python.exe'
$d = $env:REVIEW_DIR
if (-not $d -or -not (Test-Path -LiteralPath $d -PathType Container)) { throw 'Private REVIEW_DIR required' }
$f = 'reports/resume19c/coordinate.py'
& $py -B $f facts "$d/facts-L.csv" --out "$d/facts-intake.json"
& $py -B $f facts "$d/facts-L.csv" "$d/facts-R.csv" --out "$d/facts-pre.json"
& $py -B $f facts "$d/facts-L.csv" "$d/facts-R.csv" "$d/facts-final.csv" --out "$d/facts-release.json"
```

Repeat for targeting only after its release.

```powershell
$py = '.\.venv\Scripts\python.exe'
$d = $env:REVIEW_DIR
if (-not $d -or -not (Test-Path -LiteralPath $d -PathType Container)) { throw 'Private REVIEW_DIR required' }
$f = 'reports/resume19c/coordinate.py'
& $py -B $f targeting "$d/targeting-L.csv" --out "$d/targeting-intake.json"
& $py -B $f targeting "$d/targeting-L.csv" "$d/targeting-R.csv" --out "$d/targeting-pre.json"
& $py -B $f targeting "$d/targeting-L.csv" "$d/targeting-R.csv" "$d/targeting-final.csv" --out "$d/targeting-release.json"
```

### Original plan

```powershell
$py = '.\.venv\Scripts\python.exe'
$tool = 'reports/phase17d/workflow.py'
$dir = $env:REVIEW_DIR
if (-not $dir -or -not (Test-Path -LiteralPath $dir -PathType Container)) { throw 'Set REVIEW_DIR to an existing restricted folder' }
& $py -B $tool import A "$dir/A-left.csv" --out "$dir/A-left.json"
& $py -B $tool import A "$dir/A-right.csv" --out "$dir/A-right.json"
& $py -B $tool compare A "$dir/A-left.csv" "$dir/A-right.csv" --out "$dir/A-comparison.json"
```

Record pre-adjudication agreement. Resolve and sign the complete A-final.csv first.

```powershell
& $py -B $tool freeze A "$dir/A-left.csv" "$dir/A-right.csv" "$dir/A-final.csv" --version 1.0.0 --attest-reviewed --out "$dir/A-1.0.0.json"
```

Archive the printed A digest separately under signature. Set REVIEW_A_SHA256 from that trusted record. After B submissions compare first, pause for a third complete judgment, then freeze B. Rescore only after both releases.

```powershell
$lock = "$dir/A-1.0.0.json"
$pin = $env:REVIEW_A_SHA256
& $py -B $tool import B "$dir/B-left.csv" --lock $lock --pin $pin --out "$dir/B-left.json"
& $py -B $tool import B "$dir/B-right.csv" --lock $lock --pin $pin --out "$dir/B-right.json"
& $py -B $tool compare B "$dir/B-left.csv" "$dir/B-right.csv" --lock $lock --pin $pin --out "$dir/B-comparison.json"
& $py -B $tool freeze B "$dir/B-left.csv" "$dir/B-right.csv" "$dir/B-final.csv" --lock $lock --pin $pin --version 1.0.0 --attest-reviewed --out "$dir/B-1.0.0.json"
& $py -B reports/phase17d/rescore.py $lock --pin $pin --out "$dir/A-1.0.0-sensitivity.json"
```

### Candidate plan

Use the later [candidate binding](../phase20a/freeze.py) with its own A universe. Compare first. Only after adjudication supply CA-final.csv. Sign the returned digest separately.

```powershell
$c = 'reports/phase20a/candidate.py'
$r = 'reports/phase20a/freeze.py'
& $py -B $c A "$d/CA-L.csv" "$d/CA-R.csv"
& $py -B $r A "$d/CA.json" 1.0.0 "$d/CA-L.csv" "$d/CA-R.csv" "$d/CA-final.csv"
```

Set CANDIDATE_A_SHA256 from that register. Compare B before requesting CB-final.csv. Freeze after adjudication. Mapping sensitivity keeps the evidence labels fixed. Correcting labels needs a separate release.

```powershell
$pin = $env:CANDIDATE_A_SHA256
if ((Get-FileHash -LiteralPath "$d/CA.json" -Algorithm SHA256).Hash -ne $pin) { throw 'Candidate A digest mismatch' }
& $py -B $c B "$d/CB-L.csv" "$d/CB-R.csv"
& $py -B $r B "$d/CB.json" "$d/CA.json" $pin "$d/CA-L.csv" "$d/CA-R.csv" "$d/CA-final.csv" 1.0.0 "$d/CB-L.csv" "$d/CB-R.csv" "$d/CB-final.csv"
& $py -B $r score "$d/CA-sensitivity.json" "$d/CA.json" $pin "$d/CA-L.csv" "$d/CA-R.csv" "$d/CA-final.csv"
```

### Blinded answer submissions

Use the A form first, B second. Each result has a separate private destination.

```powershell
& $py -B reports/phase19a/ratings.py reports/phase19b/snapshot/restricted "$d/19b-A.csv" "$d/19b-B.csv" "$d/19b-agreement.json"
& $py -B reports/phase19a/ratings.py reports/hosted19c/pilot_snapshot/private "$d/19c1-A.csv" "$d/19c1-B.csv" "$d/19c1-agreement.json"
& $py -B reports/phase19a/ratings.py reports/phase19c2/pilot_snapshot/private "$d/19c2-A.csv" "$d/19c2-B.csv" "$d/19c2-agreement.json"
```

Preserve pre-resolution counts, raw agreement, categorical Cohen kappa, link exact agreement, F1 and Jaccard, ordinal linear weighted kappa, missingness and undefined metrics. Flag all divergent or uncertain judgments, critical errors and conflicting rationales. The adjudicator checks even unanimous cases against dated authority, records reasons and preserves unresolved uncertainty. Keep originals, adjudication, dissent and final release separate. Never adjudicate to maximize a score.

## Independent confirmation remains blocked

* Researcher supplies source and baseline commits, original corpus, index and model digests, dependencies, development texts and family exclusions, locked runner and analysis hashes, cost limits and the failed generation disposition. Never repurpose a development batch for confirmation.
* Supervisor signs a sampling frame, strata, weights, language, law date, endpoint, power, dependence assumptions, attrition, exclusions, failure treatment, critical-error margin, multiplicity, funding and access rules. [20B scenarios](../phase20b/REPORT.md) are illustrative.
* Independent legal authors create original English families privately per the [card](../phase20b/DATASET_CARD.md), with provenance, facts, ambiguity, ordered dependencies, mandatory groups of alternative evidence, dates, actions and reasons. Double review and adjudicate before sealing. Separate familiar, disjoint and enriched challenge families.
* Custodian alone uses [custody.validate](../phase20b/custody.py) and both development sets plus all exposed examples. Inspect lexical and semantic neighbours and lineage manually. Keep families together, retire exposed items, seal a version and signed digest on controlled storage, log access and release only approved aggregates. No sealed questions in development or unauthorized external services.

For metadata preflight only, populate two private copies of [the template](../resume19c/approval-template.json) with 12 independently authenticated digests, approved versus observed. No question data.

```powershell
& .\.venv\Scripts\python.exe -B reports/resume19c/coordinate.py preflight "$env:REVIEW_DIR/approved.json" "$env:REVIEW_DIR/observed.json"
```

Matching metadata grants no access. The [handoff](../resume19c/HOLDOUT.md) requires a separately bound and verified runner, nonsealed dry checks and signed approval before any exclusive reservation. No certified adapter or reservation exists. The [unapproved protocol](../phase20c/PROTOCOL.md) proposes a single counterbalanced paired execution, missing outputs counted as failures, blinded legal adequacy without critical error, a positive lower 95% family bootstrap bound and no increase in observed critical errors. It specifies 10,000 draws, seed 1912 and Holm adjustment for approved secondary families. No run or interim inspection is authorized.
