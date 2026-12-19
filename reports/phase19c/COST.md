# Availability and resource record

The [original usage](../phase19b/snapshot/cost.json) shows 123,323 input and 76,734 output tokens across 98 distinct returns. The last successful archived response reported a 100-request limit, two remaining requests and 8000 tokens per minute. The next attempt returned HTTP 429 with Retry-After 2024 seconds. Its local archive timestamp is 19 December 2026 01:32:06 Dhaka time. The retry interval extends to approximately 02:05:50 locally. This is an earliest retry time and does not establish capacity for the controlled batch. No private billing console or later quota confirmation was available.

The preflight happened inside that backoff interval. **No Phase 19C requests were sent.** Zero hosted tokens, USD 0 and no observable inference latency. No tier change or probing calls. The earlier Free confirmation authorizes free usage only. The [provider rate-limit guide](https://console.groq.com/docs/rate-limits) distinguishes token and request limits. Use the account's current allowance at resumption.

|Stage|Question slots|Unique requests|Serialized request characters|Maximum completion tokens|
|---|---:|---:|---:|---:|
|Pilot|16|13|77,543|26,624|
|Full, separate|220|169|1,448,696|346,112|

Character totals use Python json.dumps with ensure_ascii false, not a tokenizer. The largest payloads are 13,266 and 44,648 characters respectively. Large source sets may exceed the minute allowance even in isolation. Preserve failures and avoid context reductions. The prospective token reserve is a planning guard. Pacing handles one request per 61 seconds and the worker stops on API errors or insufficient recorded capacity. Per-call wall seconds exclude this pacing. Quota recovery and successful provider schema compilation remain unverified.

The offline audit and tests run on CPU using the existing Python environment, archived JSON and jsonschema. No embeddings, searches, GPU jobs or new dependencies were required. See the timed [test log](regression/19c.log).
