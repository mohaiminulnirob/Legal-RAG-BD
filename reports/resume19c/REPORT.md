# Outstanding pre-manuscript evaluation · 19 December 2026

**Hosted phase blocked before the first pilot request.** The frozen [prospective configuration](../phase19c/prospective.json), [criteria](../phase19c/DESIGN.md), model, architecture and development data are unchanged. No manuscript, further architecture experiment or confirmation.

## Availability and costs

- The earlier 429 at 01:32:06 Dhaka time specified 2,024 seconds of backoff, ending at approximately 02:05:50. At 07:28:26 the [model metadata check](availability.json) returned HTTP 200 and active status for openai/gpt-oss-120b. It supplied no quota headers.
- A separate non-study Free-tier [quota probe](quota.json) at 07:28:57 returned HTTP 200, used 72 prompt and one completion token and cost USD 0. Provider queue plus processing took about 0.311 seconds. This was a one-token availability check with no benchmark question. The API reported 25 requests remaining out of 100 per day and 7,927 of 8,000 tokens remaining **per minute**. These are point-in-time balances. No other model or paid service was used.
- [Groq's header definitions](https://console.groq.com/docs/rate-limits) distinguish daily requests and minute tokens. The model's published 200,000 daily token limit does not identify remaining daily tokens. Prior usage of 200,057 reported tokens, possible caching, shared organization usage and replenishment prevent an exact inference. Backoff expiry permits another request but does not establish the 100,000-token pilot reserve. No daily balance was returned or independently confirmed. Do not substitute the published limit, the minute balance, an elapsed-time estimate or the old credentials confirmation.
- [Phase 19C costs](cost.json) exclude the availability probe. Pilot and full evaluation consumed zero tokens and USD 0. No pilot completion latency, reasoning consumption per answer or compliance rate can be estimated. Historical costs and failures remain in [19B](../phase19b/snapshot/cost.json).

## Evaluation and blockers

The researcher confirmed that only the 200,000/day ceiling was visible. If the console does not show a balance, an organization owner can instead establish a conservative lower bound from complete usage records for this model across all projects. Count all tokens, even cached ones, over the entire applicable window. A practical fallback is a documented 24-hour interval without any other use, with a fresh quota check and its tokens deducted. If this probe was the last activity, a conservative recheck time is **after 07:30 Dhaka time on 20 December 2026**, subject to intervening usage, plan changes and any later provider backoff. This is a suggested verification time, not an asserted reset or an automatic job.

[Per-arm table](evaluation.csv) · [historical results](../phase19b/snapshot/technical.csv) · [pilot assignments](../phase19c/pilot_checkpoint/ledger.json) · [full assignments](../phase19c/full_checkpoint/ledger.json)

|Stage|Scheduled slots|Distinct payloads|Returned slots|Decision|
|---|---:|---:|---:|---|
|Historical 19B|220|169|125|Separate legacy configuration|
|19C pilot|16|13|0|Capacity unverified|
|19C full|220|169|0|Pilot clearance absent|

Both prospective request schedules were rebuilt and checked against every frozen hash. Each pilot arm has four unattempted questions (q001, q043, q048, q049). All four full arms have 55 unattempted slots. Completion, schema validity, required keys, citation checks, policy, limitation compliance, absence of repairs and one substantive answer per system are all unassessed. No pilot failures occurred because there were no attempts. No pass or fail decision, acceptance freeze, new answer package or full execution. The historical technical checks cannot substitute for a pilot.

|Blocker|Owner and release condition|
|---|---|
|Pilot capacity|Researcher verifies the Free organization has at least 13 requests and 100,000 tokens actually available for this model. Reserve this window against other organization usage.|
|Full study|Require successful technical freeze, then use sufficient confirmed free windows. Deduplicate only within each stage.|
|Legal review|Coordinator distributes [masked materials](COORDINATOR.md) and records genuine submissions and adjudication. Both blank 55-row fact forms are ready. Historical answer packets rechecked at 120 nonempty outputs each. No new ratings.|
|Confirmation|[Supervisor, contributors and custodian](HOLDOUT.md) supply approvals, validated private execution binding and sealed independent data. No test dataset accessed or generated.|

## Reproduction and conditional resume

From the root in PowerShell. Use an unused private destination for every new export. The current snapshot has no inference side effects.

```powershell
$py = '.\.venv\Scripts\python.exe'
$batch = 'reports/phase19c/batch.py'
& $py -B reports/resume19c/checkpoint.py
& $py -B reports/phase20e/verify_snapshot.py
& $py -B -m unittest discover -s reports/resume19c -v
```

Only after checking the organization [limits](https://console.groq.com/settings/organization/limits) and usage, supply actual remaining balances. If the daily token reserve cannot be established, stop. These commands call the frozen implementation. A full pilot takes at least 12 minutes of pacing.

```powershell
[int]$requests = Read-Host 'Verified free requests remaining'
[int]$tokens = Read-Host 'Verified daily tokens remaining'
if ($requests -lt 13 -or $tokens -lt 100000) { throw 'Pilot capacity unconfirmed' }
& $py -B $batch run --stage pilot --confirmed-free --requests $requests --tokens $tokens
if ($LASTEXITCODE) { throw 'Check receipts before proceeding' }
& $py -B $batch snapshot --stage pilot --out reports/phase19c/pilot_results_v1
& $py -B reports/resume19c/checkpoint.py --tables reports/resume19c/after_pilot
```

Inspect after_pilot/cost.json and the pilot ledger even if the worker returns success. A worker can stop on quota without a process error. On an ambiguous attempt or API failure, reconcile receipts first. Do not delete attempts. A completed technical failure ends the version. Only after a complete pass run the freeze command, then recheck free balances for each full window.

```powershell
& $py -B $batch freeze
if ($LASTEXITCODE) { throw 'No full-study clearance' }
```

In each confirmed free window after the accepted lock exists, run the following with fresh balances and a unique private output directory. Respect any Retry-After before resuming. Never rerun an already metered request. The full namespace is separate by design. No pilot, check or legacy output may count as a full trial.

```powershell
[int]$requests = Read-Host 'Verified free requests available this window'
[int]$tokens = Read-Host 'Verified tokens available this window'
& $py -B $batch run --stage full --confirmed-free --requests $requests --tokens $tokens
& $py -B $batch snapshot --stage full --out (Read-Host 'New restricted snapshot path')
```

## Verification

[201 prior tests](regression/20e.log), [16 generation tests](regression/19c.log) and [three coordinator tests](regression/intake.log) passed. Historical integrity covers 140 baseline files, 92 earlier artifacts, 419 Phase 20E entries, the ZIP and 27 Phase 19C entries. Earlier versions of the three root documents are retained in history. Use checkpoint.py for version-aware verification after these updates. It uses the earlier historical copies for Phase 20E and the new archive for Phase 19C. No prior manifests were rewritten.
