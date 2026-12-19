# Confirmatory handoff · blocked

The [construction protocol](../phase17d/HELD_OUT.md), [card](../phase20b/DATASET_CARD.md), [sample-size and custody checks](../phase20b/custody.py) and [proposed protocol](../phase20c/PROTOCOL.md) support preparation. This is not an approved or end-to-end certified execution environment. No sealed item or label was accessed. No reservation was made.

|Owner|Must supply before access|
|---|---|
|Researcher|Immutable source and baseline commits, candidate configuration, original corpus and index digests, dependency and model snapshot, fixed inference and budget settings, generation pilot disposition, scorer, development exclusion texts and family registry, approved compute and free-tier plan. Provide these to the custodian without receiving test data.|
|Supervisor or institution|Signed ethics and data-use disposition, roles and masking rules, consent and private retention procedure, scope date, language, sampling frame, stratum weights, power assumptions, family size, acceptable attrition, endpoints, exclusions, critical-error margin, stopping and multiplicity rules. Approve budget and publication permissions separately.|
|Independent legal authors and reviewers|Original English scenarios and family IDs, ordered objectives, alternative evidence groups, applicability dates, missing and disputed facts, exceptions, acceptable answers, citations, outcomes and rationale. Two independent reviews and separate adjudication with pre-resolution agreement and current-law checks. Supply only to the independent custodian.|
|Independent custodian|Secure environment, sealed version and signed digest, disjoint-family and overlap audit, masked assignments, access register, independently verified runner and analysis hashes, job reservation, receipts, exclusion log and controlled aggregate disclosure.|

The existing 5, 10 and 15 percentage point power scenarios are illustrations, not an approved size. Before sealing, apply custody.validate only inside the custodian's environment with both development sets, all previously seen examples and forbidden families. It checks schema, normalized character overlap and within-item dependency order. It cannot prove independent authorship or exclude semantic paraphrases. Review local semantic neighbours, provenance, repeated families, language scope and all contested records. Never send sealed inputs to an external service without explicit data authorization.

## Metadata preflight only

Make two private copies of [approval-template.json](approval-template.json). Populate all 12 values with lowercase SHA-256 digests of signed, versioned records. The approved register comes from the supervisor and custodian. The observed register comes from independent inspection of the actual frozen environment. Neither file may contain questions or labels. Verify signatures and permissions outside the software.

```powershell
& .\.venv\Scripts\python.exe -B reports/resume19c/coordinate.py preflight "$env:REVIEW_DIR/approved.json" "$env:REVIEW_DIR/observed.json"
```

The command fails closed on missing, placeholder or mismatched entries. A match cannot authorize access. The Phase 20C gate and exclusive reservation primitive do not run inference or authenticate signatures. The development batch is fixed to pilot questions and must never be pointed at a sealed benchmark. A custodian must separately bind the approved runner to their private schema, dry-run controls on non-sealed fixtures, validate masking and the analysis plan, then reserve once on controlled immutable storage. If a working approved execution adapter is absent, keep confirmation blocked.

Use the preregistered paired primary outcome and family-level resampling only after approval. Keep raw records and omissions, record budget differences and report missing outputs as failures. Do not tune after exposure. Retire exposed families before any further development.
