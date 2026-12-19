# Phase 19C.1 hosted pilot · final technical decision

**Failed on 19 December 2026. Stop this version.** All 13 distinct calls returned normally. Three of 16 scheduled system outputs passed strict validation, representing two distinct responses. No adjustment, retry, full-study acceptance freeze, model change or reasoning change followed. The [full ledger](full_snapshot/ledger.json) records 220 unattempted slots, representing 169 unattempted payloads and zero cost.

[Prospective criteria](../phase19c/DESIGN.md) · [Assigned results](pilot_summary/assignments.csv) · [Comparative table](pilot_summary/comparison.csv) · [Paired counts](pilot_summary/paired.csv) · [Failure ledger](pilot_summary/diagnostics.json) · [Resource totals](pilot_summary/usage.json) · [Reproduction](REPRODUCE.md)

## Availability, cost and scope

The updated credential was loaded directly from the local environment file. [Model metadata](auth.json) confirmed authentication and availability. The organization operator confirmed Free status and at least 100,000 available tokens. The same-model [quota check](quota.json) returned 27 daily requests remaining out of 100 and 7,927 tokens in the current minute out of 8,000. Groq does not report the daily token balance in those headers. The separate check used 72 input and one output token with USD 0 charged. No key rotation occurred within the study.

The [unchanged 19C.1 schedule](../phase19c/prospective.json) used Groq Chat Completions, openai/gpt-oss-120b, low reasoning effort, temperature zero, a 2,048-token ceiling and strict schema. All 16 scheduled outputs for four deliberately selected development questions were retained. Three adaptive pairs shared identical requests (q001, q048 and q049). The pilot and historical generation results are separate experiments.

## Prospective checks

|Check|Observed|Result|
|---|---:|---|
|All calls completed with usage|13/13 distinct, 16/16 slots|Pass|
|Required fields and exact schema|16/16|Pass|
|No repairs|0 repairs|Pass|
|Matching limitation for selected outcome|9/16|Fail|
|Terminal policy check across all outputs|12/16|Fail|
|Grounded claim-bearing outputs with valid span lists|7/7 applicable|Pass|
|Independently resolved span occurrences|28/28, no unknown or invented span|Pass for technical traceability|
|Substantive validated answer in each arm|2/4 arms|Fail|
|Every output passes strict validation|3/16|Fail|

There were no provider errors, truncations, empty outputs or malformed JSON. Every one of the 25 grounded points selected an available span. The 28 references include repeated selections and shared inputs. The diagnostic script checked each key against the original request text and source slice. Only accepted outputs reached the renderer. Four distinct-per-slot rendered references correspond to two underlying spans on the shared q048 answer. No reference was added to rejected outputs. Existence of an excerpt does not prove entailment, legal relevance, freshness or correctness.

Of seven uncertainty outputs, five avoided extraneous fields under the structural policy rule and only one passed all checks. The one native forced-uncertainty control, q043 candidate, passed. Both forced scope controls failed. The structural policy metric can pass despite an incompatible limitation. No native clarification control occurred, so live clarification compliance remains untested.

## Matched results

![Four-question comparison](pilot_summary/comparison.svg)

|System|19B complete|19C complete|19B strict|19C strict|19C structural policy|Grounded points linked|
|---|---:|---:|---:|---:|---:|---:|
|Conventional|3/4|4/4|0/4|0/4|2/4|5/5|
|Original adaptive|2/4|4/4|0/4|1/4|3/4|14/14|
|Candidate adaptive|3/4|4/4|0/4|2/4|3/4|6/6|
|Source-free|4/4|4/4|2/4|0/4|4/4|Not applicable|
|Total|12/16|16/16|2/16|3/16|12/16|25/25|

The technical pass count gained three slots and lost two. No slot passed both validators. The apparent gain of 6.25 percentage points depends on counting the shared q048 answer twice. Both versions had exactly two passes per 13 distinct requests. Completion gained four slots with no losses. The systems, API settings, validation contracts, prompt length and token budget differ across versions. Four purposively selected questions do not support population inference or a significance claim. No historical metrics were overwritten.

## All failures

|Question|Conventional|Original adaptive|Candidate adaptive|LLM-only|
|---|---|---|---|---|
|q001|Prose|Prose|Prose|Limitation|
|q043|Terminal fields|Point limit|Pass, uncertainty|Limitation|
|q048|Prose|Pass, answer|Pass, answer|Limitation|
|q049|Limitation|Limitation|Limitation|Limitation|

- **Limitations, seven slots and six distinct calls.** All four memory outputs chose uncertainty with unverified instead of uncertainty. The memory instruction and the outcome-specific validator impose competing signals. The three grounded q049 outputs used clarify with uncertainty or out-of-scope and included an impermissible question.
- **Prose, four slots and three distinct calls.** All grounded q001 outputs wrote section and code in free text. Conventional q048 wrote section. The frozen validator rejects these terms regardless of statutory accuracy.
- **Point limit, one.** Original adaptive q043 returned three information points and three explanation points. Each field allows at most two.
- **Terminal fields, one.** Conventional q043 included one missing-fact question under uncertainty. There were no substantive answer points in that output. The first-error categories are exclusive, while separate policy checks also flag q049.

q048 illustrates the difference between technical and legal validation. Both adaptive systems produced the same technically accepted response despite the pilot's expected clarification. The other technical pass was an uncertainty response. Neither observation establishes legal correctness.

## Computational comparison

[Matched measurements](pilot_summary/matched.json) use 13 unique requests per version. Prompt tokens increased from 10,982 to 19,167. Output tokens fell from 9,407 to 2,449, including a reduction from 4,934 to 966 reasoning tokens. Total tokens rose from 20,389 to 21,616. The new pilot used 1,483 non-reasoning completion tokens. The separate capacity check brings this session's metered total to 21,689 tokens. USD 0 on Free.

Summed request latency fell from 35.97 to 11.82 seconds, with median latency falling from 1.92 to 0.70 seconds. Mean pilot request time was 0.91 seconds. These measurements exclude the 61-second pacing intervals and reflect single runs. The shorter outputs include non-answers. No causal latency or answer-quality claim follows.

## Review, integrity and next steps

The private snapshot has two independently randomized [review packets](REPRODUCE.md) with 16 nonempty outputs each, blank forms and exact span indexes. Raw rejected outputs remain available for human error assessment. Do not distribute the private assignment key. Reviewer ratings, agreement, independent legal validation and held-out results remain absent.

All 220 existing tests passed. The archived baseline, previous research registers, earlier root documents, active pilot receipts, both frozen schedules and reviewer packet mappings were verified. Use [verify_hosted.py](verify_hosted.py) with the [integrity register](integrity.sha256). The [technical ZIP](technical_supplement.zip) includes only allowlisted sources, documentation and aggregate results.

Keep the research candidate and historical findings unchanged. Do not run the 19C.1 full study. Any future generation changes need a separately authorized version and prospective evaluation. Clinical or legal advice, deployment safety and manuscript readiness are outside this technical result.
