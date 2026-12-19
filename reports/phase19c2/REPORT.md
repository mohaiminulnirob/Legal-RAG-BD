# Phase 19C.2 · final bounded reliability study

**Close the generation experiment. The pilot cannot pass.** The frozen scheduler reports blocked because the Free organization exhausted its request allowance with q050 conventional still unattempted. Eight HTTP 400s already violate the universal completion criterion. No system returned a validated substantive answer. One outstanding assignment cannot change that finding. No full-stage request, automatic repair, tuning, model change, paid usage or reasoning change followed.

## What changed

The [prospective design](DESIGN.md) and [freeze](prospective.json) precede the first request by about 20 seconds. The [implementation](control.py) moved state-determined responses and mandatory limitations to local construction. An answer-capable system may still abstain. Grounded claims select supplied spans and only the renderer builds a citation label and quotation. It rejects free references without editing prose. Fixed slots bound point counts but do not ensure preservation of every legally important exception. Cautions are restricted to six categories and all selected cautions are rendered. The clarification path is tested offline only. No selected terminal state required clarification here. [Replay and root causes](ROOT_CAUSES.md) show why a deterministic limitation alone resolves only four historical rejections.

## Frozen gate audit

|Measure|Observation|
|---|---|
|Schedule|24 assignments across six development questions. Five local and 19 hosted assignments. Deduplication gives 16 required requests.|
|Provider completion|7/15 attempted requests completed normally, 7/16 scheduled. Eight failed, one unattempted. Shared failures affect 11 hosted assignments. 7/19 scheduled hosted assignments completed.|
|JSON, schemas and required fields|7/7 normal returns parsed and met the closed schema. Five local constructions conformed separately. HTTP errors do not count as completions.|
|Assembly, mandatory limitations and state|12/12 available normal or local outputs passed the unchanged canonical guard and the new assertions. Seven hosted abstentions, one local uncertainty, four local out-of-scope responses. No incompatible terminal fields or dropped selected cautions in accepted outputs.|
|Citations and substantive support|No accepted answer required citations. Exact extraction and invalid IDs were tested offline. Live point coverage, quotation accuracy and overlap on accepted answers are undefined. No inference of perfect citation quality.|
|Substantive answer gate|0/4 systems supplied a valid answer. No silent edits, retries or repair.|
|Technical passes|12/24 scheduled, including five local. Distinct hosted passes 7/16 scheduled. Independent legal correctness remains unassessed.|

|Arm|Local passes|Hosted passes|Rejected assignments|Unattempted|Strict total|
|---|---:|---:|---:|---:|---:|
|Conventional|0|2|3|1|2/6|
|Original adaptive|2|1|3|0|3/6|
|Selected adaptive|3|0|3|0|3/6|
|LLM-only|0|4|2|0|4/6|

On the repeated questions strict totals were 2/16 in 19B, 3/16 in 19C.1 and 8/16 in 19C.2. The two additional questions yielded 2/8 in 19B and 4/8 scheduled here, with one unattempted. See [matched interpretation and figure](COMPARISON.md) and [all denominators](comparison.csv). Higher pass counts mainly reflect terminal handling and abstention. They cannot establish improved legal answers.

## Why the hosted gate failed

[Error audit](provider_errors.json) preserves the distinction between the provider's decision and offline checks. Counts here deduplicate by request.

* q001 conventional was HTTP 400. The first runner retained status but no body or usage. Its exact cause and any generated draft are unknown.
* Seven other 400s returned json_validate_failed with diagnostic text. All seven messages cite condition1. Five drafts conform to the local Draft 2020-12 schema. These include both the literal NONE and condition objects as explicitly permitted by the nested union. This is evidence of a provider/local validation discrepancy. Its internal cause cannot be determined from the error messages.
* Four of those five drafts also pass the canonical guard offline (q001 adaptive, q043 memory, q048 adaptive and q048 memory). The q002 adaptive draft includes a free statutory title and provision number and fails the prose guard. Even a legitimate title must come from metadata in this contract.
* q048 and q002 conventional also fail locally. Objects use NONE in a mandatory primary span position. Absence is permitted only as the whole optional slot or a secondary selection. These are invalid references, without evidence of a fabricated statute. No draft was repaired or accepted.
* All normal returns abstained. The intended structured answer pathway therefore has no positive hosted demonstration. The design cannot establish that the systems can answer difficult questions, recognize every limitation or make legally appropriate scope decisions.

## Cost and stopping

The [cost table](cost.csv) sums distinct requests once. Seven usage records report 11,135 input and 566 completion tokens including 194 reasoning tokens, 11,701 total. Usage for eight HTTP failures is unknown. The [operational reserve](reservations.json) of 54,996 including metered usage is a planning estimate only. Free API expenditure was USD 0. Total measured request time was 49.634 seconds, median 0.925 seconds, excluding pacing and pauses. The final header showed 0/100 remaining requests, a 24-hour request reset and 7,389/8,000 minute tokens remaining. No credential rotation or quota probes. The [full schedule](full_schedule.csv) retains all 220 unattempted slots, including 15 local routes and 161 distinct potential hosted requests. No pilot output was counted as a full-stage observation.

## Review and verification

[Reproduction and coordinator instructions](REPRODUCE.md) cover operational changes, verification and review. Two independently randomized blank packets under pilot_snapshot/private contain 22 items each. These include 12 accepted outputs and ten rejected diagnostic assignments, including duplicates. q001 conventional has no saved text and q050 conventional has no attempt. Keep the key, ledgers, cache and diagnostics restricted. No reviews were solicited or fabricated.

201 earlier tests, 16 original generation tests in the original empty-cache fixture, three coordinator tests and 11 new tests passed. A populated historical cache breaks one original test's setup assumption. Both the direct failure and isolated rerun are retained under regression. The [verifier](verify.py) checks prior manifests including all 140 protected files, 73 historical hosted hashes, the prospective freeze, receipt uniqueness, output text, selected cautions, review forms and comparative tables. The [current manifest](integrity.sha256) includes the updated root reports.

Keep this as a negative development result. The remaining research requirements are genuine independent legal review, corpus verification, independent sealed benchmark construction and prospective approval. No confirmatory run, Phase 21 or manuscript work.
