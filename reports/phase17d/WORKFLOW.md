# Independent review and adjudication runbook

**No responses, reviewer identities, adjudicated decisions or releases are supplied.** The [Phase 17C instructions](../phase17c/REVIEW.md) govern masking. Use two independent Bangladesh legal-domain reviewers and a separate adjudicator. A coordinator records qualifications, conflicts, prior exposure, scope date, assignments, delivery and lock times in a restricted register. Use pseudonymous, stable codes. Never send analysis, results or B materials during A. Keep original submissions, hashes and adjudication records outside source control in an access-controlled directory.

## Packet check and data contract

Use copies of [A objectives](../phase17c/export/A_objectives.html) and [A CSV](../phase17c/export/A_form.csv). Preserve the column names, order and key cells. A contains 62 objective rows plus q049, q050 and q055 scope rows. Complete the independent issue list before expanding each plan. Repeated question rows may repeat this list. For each candidate explain scope, dependencies, alternatives and material omissions. Enter one of equivalent, partial, different, missing or ambiguous. Only equivalent gets a local system_id, used at most once per question. For scope rows use scope_in, scope_out or scope_uncertain without system_id. Confidence is low, medium or high. Only missing_or_extra and conditional system_id may be blank. Use reason to retain uncertainty, alternatives and adjudication rationale.

After locking A, release [B evidence](../phase17c/export/B_evidence.html) with [B CSV](../phase17c/export/B_form.csv). There are 55 rows, one per question. For the existing free-text form, this processing protocol standardizes annotation_adequacy as adequate, partial, inadequate or uncertain. Use justified_response equal to answer, clarify, uncertainty or out_of_scope. Put rationale and qualifiers in notes. Record required facts, alternative IDs and citations with dates, and support by step and rank. Use explicit none or not applicable with a reason when appropriate. Only disagreements and notes may be blank for individual B submissions. Final adjudication requires notes. Do not enter free prose into categorical cells. A full benchmark correction needs a separate reviewed version.

For either stage, export UTF-8 CSV with optional BOM, one code per file, ISO calendar dates YYYY-MM-DD and properly quoted embedded commas or newlines. Codes start with an ASCII letter or digit, followed by at most 63 letters, digits, dots, underscores or hyphens. The importer strips surrounding whitespace, checks exact headers, keys, field counts, dates, completeness, vocabulary and local references, and orders records canonically. Preserve raw bytes. Open untrusted CSV as text with spreadsheet formula interpretation disabled. JSON output contains private notes.

## Commands after real submissions arrive

Run from the repository root in the repaired environment. The examples assume an existing restricted directory in the REVIEW_DIR environment variable. Replace file names with the actual coordinator's records. Commands read original CSVs each time and refuse output replacement.

```powershell
$py = '.\.venv\Scripts\python.exe'
$tool = 'reports/phase17d/workflow.py'
$dir = $env:REVIEW_DIR
if (-not $dir -or -not (Test-Path -LiteralPath $dir -PathType Container)) { throw 'Set REVIEW_DIR to an existing restricted folder' }
& $py -B $tool import A "$dir/A-left.csv" --out "$dir/A-left.json"
& $py -B $tool import A "$dir/A-right.csv" --out "$dir/A-right.json"
& $py -B $tool compare A "$dir/A-left.csv" "$dir/A-right.csv" --out "$dir/A-comparison.json"
```

Check each command's exit status. Import and compare record SHA-256 hashes. Verify these against the signed intake register again before freeze. Comparison includes categorical discrepancies plus a separate list of fields differing in wording. Treat prose differences as review prompts. Log substantive disagreements even when categories agree. Redact reviewer codes if needed in adjudicator-facing copies. Have the third reviewer return a complete original-format sheet, resolving conflicts jointly by question. Check unanimous decisions too. Require written reasons for all decisions and any departure from consensus. Keep unresolved objectives ambiguous with no link. Never award duplicate credit or resolve a conflict by observing evaluation scores.

Only following documented independent reviews and coordinator sign-off, use the attestation switch. It records a human assertion. Software cannot authenticate reviewers or prove masking. Each final date must be on or after the two input dates. Use a single release directory, one unique version per release and no reuse of retired version names.

```powershell
& $py -B $tool freeze A "$dir/A-left.csv" "$dir/A-right.csv" "$dir/A-final.csv" --version 1.0.0 --attest-reviewed --out "$dir/A-1.0.0.json"
```

Record the printed digest in a **separate signed register** with version, date, predecessor digest, reason, signatory and original form hashes. Archive the release read-only. The JSON includes all three canonical sheets, source hashes, trace and benchmark digests, prior manifest digest and the adjudicated map. The [schema](mapping.schema.json) covers structure. Python also validates the exact benchmark keys, one-to-one semantics, identities and chronology. Pinning detects changes relative to the trusted register. It is not a digital signature or OS-level immutability. Major versions change rubric or scope, minor versions change adjudicated links, patches correct non-decision metadata. Retain old versions. Do not use a digest computed solely from a file whose provenance is being checked.

```powershell
$lock = "$dir/A-1.0.0.json"
$pin = $env:REVIEW_A_SHA256
& $py -B $tool import B "$dir/B-left.csv" --lock $lock --pin $pin --out "$dir/B-left.json"
& $py -B $tool import B "$dir/B-right.csv" --lock $lock --pin $pin --out "$dir/B-right.json"
& $py -B $tool compare B "$dir/B-left.csv" "$dir/B-right.csv" --lock $lock --pin $pin --out "$dir/B-comparison.json"
& $py -B $tool freeze B "$dir/B-left.csv" "$dir/B-right.csv" "$dir/B-final.csv" --lock $lock --pin $pin --version 1.0.0 --attest-reviewed --out "$dir/B-1.0.0.json"
& $py -B reports/phase17d/rescore.py $lock --pin $pin --out "$dir/A-1.0.0-sensitivity.json"
```

B dates must be on or after the latest A adjudication date. Coordinator verifies actual release order separately. B links to the A hash and never revises A. Rescoring uses A alone for alignment sensitivity. Keep results hidden from B reviewers. Scope objections and B alternatives remain logged separately so the frozen 55-query and 62-step denominators do not change. Do not interpret this sensitivity score as a legally validated benchmark result.

## Agreement interpretation

Compute agreement before adjudication. A measures exact local system ID or no-link agreement on 62 objectives. Link F1 is twice the number of shared (query, objective, system step) links divided by the sum of both link counts. Jaccard divides shared links by the union. Report both plus raw counts to expose no-link inflation. A separate binary linked/unlinked Cohen kappa ignores identity differences. IDs repeat across queries and have no global categorical meaning.

Unweighted Cohen kappa for paired nominal ratings equals (observed agreement minus independent marginal chance agreement) divided by (one minus chance). Report cell counts, raw agreement, marginal chance, sample size and kappa separately for A relation, A scope, B adequacy and B outcome. The adequacy category uncertain prevents assuming a complete ordinal scale. Empty or undefined ratios return JSON null. Interpret three scope items descriptively. Strong imbalance can depress kappa. Disagreement on clinical or legal meaning cannot be inferred from literal text inequality. Do not use a single agreement threshold to erase disputed labels. For uncertainty intervals resample whole scenario families, preserving paired reviews.
