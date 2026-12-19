# Phase 19C · generated-answer reliability checkpoint

19 December 2026 · **Offline implementation verified. Hosted pilot blocked. No legal evaluation.**

## Evidence and decision

[Failure analysis](FAILURES.md) · [Prospective experiment](DESIGN.md) · [Cost and availability](COST.md) · [Reviewer preparation](REVIEW.md)

The original 19B pilot data cover 98 unique returns from 169 scheduled payloads. The [audit](failure_totals.json) reproduces 17 original validator passes. Every malformed or empty output reached the shared generation limit. Wrong types, prohibited inline references, absent citations and quotation errors overlap. The old renderer has no demonstrated quote-corruption defect. The validator collapsed distinct error types and could not establish legal truth.

**Keep the research architecture unchanged.** Use [19C.1](pipeline_v1.py) as an isolated generation experiment only. It indexes original source strings into contiguous spans with original offsets. Model-selected keys are restricted to this request. The renderer builds each reference using the original chunk ID, source label and unmodified substring. No reference is added to an uncited claim. A correct substring may be irrelevant, partial, associated with a wrong corpus label or quoted out of context. Independent review remains essential.

The original validator runs on a projection after schema and policy checks. All substantive points require explicit support in grounded mode. An ungrounded diagnostic answer cannot cite. Terminal uncertainty and scope messages permit no answer text. Clarification requires a targeted question. Deterministic limitations are chosen from a controlled vocabulary. The only repair unwraps a complete JSON fence once, records the change and excludes it from pilot acceptance. Duplicate keys, nonfinite numbers, unknown spans and partial generations fail closed. The model must still select the right provision and maintain substantive conditionality. Regex restrictions can overreject valid wording.

## Technical comparison

|Measure|Phase 19B distinct returns|19C hosted pilot|19C full|
|---|---:|---|---|
|Scheduled unique payloads|169|13|169|
|Returned|98|0|0|
|Provider completed|62/98|Unavailable|Unavailable|
|Required keys present among complete|62/62|Unavailable|Unavailable|
|Wrong prose field types among complete|18/62|Unavailable|Unavailable|
|Literal quotations|13/32 occurrences|Unavailable|Unavailable|
|Strict technical passes|17/98|Unavailable|Unavailable|
|Model charge|USD 0|USD 0|USD 0|

No improvement estimate is available. The [pilot ledger](pilot_checkpoint/ledger.json) and [full ledger](full_checkpoint/ledger.json) account for all 236 scheduled arm slots separately. The prior 429 and request capacity precluded a complete pilot. No live trial, partial probe, paid call, acceptance freeze or follow-up study occurred. The [prospective register](prospective.json) locks the test design and requests, distinct from an accepted configuration. Both [pilot form](pilot_checkpoint/blank.csv) and [full form](full_checkpoint/blank.csv) are empty. No new blinded answer packets can be populated until responses exist.

## Verification

- [Prior suites](regression/20e.log) passed all 201 tests. [New tests](regression/19c.log) passed 16. Synthetic fixtures exercise technical contracts only.
- All 140 protected baseline and 92 prior artifact hashes, all 419 Phase 20E snapshot entries and its ZIP digest are verified separately by verify.py. The initial 20E verification succeeded before updates. The three updated root documents were copied byte-for-byte into history. Use this verifier in the current tree because the original package verifier expects the historical root document versions in place. The original register is untouched.
- The [new integrity register](phase19c.sha256) includes current documents and archived originals. No changes to runtime, questions, expected evidence, previous outputs or statistics. No independent review, held-out evaluation or manuscript.

## Offline reproduction

From the repository root in the existing environment, use these commands. Regression reruns require a new output directory.

```powershell
$py = '.\.venv\Scripts\python.exe'
& $py -B reports/phase19c/verify.py
& $py -B reports/phase19c/audit.py
& $py -B reports/phase19c/batch.py prepare
& $py -B -m unittest discover -s reports/phase19c -v
& $py -B reports/phase20d/regress.py .tmp_test/phase19c_recheck 20e
```

## Conditional execution runbook

The [batch utility](batch.py) has no automatic paid fallback or retries. Only after the provider backoff, confirmation of the Free plan and a sufficient current allowance, supply the actual available request and token counts. Keep one writer. An attempt lock without a receipt requires manual reconciliation with the provider. Never remove a lock to improve a result. API failures remain recorded. Pilot technical failure ends this experiment.

```powershell
$tool = 'reports/phase19c/batch.py'
& $py -B $tool run --stage pilot --confirmed-free --requests $availableRequests --tokens $availableTokens
& $py -B $tool snapshot --stage pilot --out reports/phase19c/pilot_results_v1
& $py -B $tool freeze
```

Only a verified passing pilot can create accepted.json. Full execution checks that file against pilot receipts and the prospective hashes. Reconfirm sufficient free capacity for each allowed window. Use run with --stage full and the same capacity parameters, then snapshot with --stage full and a unique private destination. Saved receipts eliminate duplicate requests within each stage. Subsequent snapshots need a new integrity register. Do not combine older answers with these results. Preserve invalid records for reviewer error analysis.
