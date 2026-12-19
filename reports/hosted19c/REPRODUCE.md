# Technical reproduction and review handoff

This supplement belongs with the authorized local Legal-RAG-BD project and its [earlier supplement](../phase20e/RELEASE.md). The ZIP is a source and aggregate delta. It excludes local credentials, underlying case prompts and snapshots, raw and rendered responses, receipt IDs, assignment keys, reviewer packets and private data. Relative data links require the full authorized tree. The original generation pipeline and both prior archive registers remain immutable.

## Provenance

The active project .env value was explicitly loaded into the worker process before importing the frozen runner. No credentials are arguments or recorded fields. Only this credential, the confirmed Free plan and the specified model were used for this run. The model lookup and short quota check are separate from inference observations. The organization operator confirmed at least 100,000 available tokens. The [quota headers](quota.json) measured remaining requests per day and tokens per minute. They cannot independently verify daily tokens. The initial backoff from 19B expired before execution.

The [prospective register](../phase19c/prospective.json) records the versioned code and request schedule. The worker uses the existing batch.run function with a request allowance of 13 and the prospective 100,000-token reserve, a single worker, no SDK retries and at least 61 seconds between requests. The order, model, output cap, temperature, effort, system prompt, schema, audit and selection gates are frozen. Pilot and full storage are disjoint. Raw receipts stay in reports/phase19c/pilot. Never remove attempt locks. No new live execution is needed for verification.

## Offline verification

Run in PowerShell from the root. Use a fresh local destination. The historical checks use archived copies for each generation of the three evolving project documents.

```powershell
$py = '.\.venv\Scripts\python.exe'
$dir = 'reports/hosted19c'
& $py -B "$dir/verify_hosted.py"
& $py -B "$dir/summary.py" pilot .tmp_test/pilot_analysis
& $py -B "$dir/diagnose.py" pilot .tmp_test/pilot_analysis
& $py -B "$dir/matched.py" .tmp_test/pilot_analysis
& $py -B "$dir/figure.py" .tmp_test/pilot_analysis
& $py -B "$dir/summary.py" full .tmp_test/full_analysis
& $py -B reports/phase20d/regress.py .tmp_test/hosted_regression 20e
& $py -B -m unittest discover -s reports/phase19c -v
& $py -B -m unittest discover -s reports/resume19c -v
```

Inspect the original pilot ledger and source spans in restricted storage only. Confirmation of control flow and citation resolution does not evaluate statutory currency, semantic relevance or legal entailment. No individual steps, duplicate outputs or repeated systems are treated as independent replicates.

## Coordinator-only instructions

Use the [independent runbook](../resume19c/COORDINATOR.md), [19C reviewer instructions](../phase19c/REVIEW.md) and [rubric](../phase19a/RUBRIC.md). After clearance, give each reviewer only their own A or B folder from pilot_snapshot/private. It contains answers.jsonl, blank form.csv and span_index.jsonl keyed by randomized code. The span index resolves the original span selections for raw responses, including ones that failed technical validation. It adds no claims or citations. Assess only selections actually made. Keep PRIVATE.json, the study labels, hashes, outcome counts and this analysis away from reviewers. Record any possible unmasking from repeated content, forms or absence of evidence. Do not mix versions. Treat all material as research data, never deployable legal advice. Keep the files private and do not distribute any submissions without approval. Use the following after receipt of genuine independent forms.

```powershell
& $py -B reports/phase19a/ratings.py reports/hosted19c/pilot_snapshot/private "$env:REVIEW_DIR/left.csv" "$env:REVIEW_DIR/right.csv" "$env:REVIEW_DIR/pilot_agreement.json"
```

Preserve pre-adjudication scores and rationales. Genuine legal validation and independent held-out review remain separate requirements. The full namespace is unattempted and has no reviewable generated text.
