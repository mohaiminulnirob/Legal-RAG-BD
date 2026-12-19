# Phase 19B · Hosted generation and technical answer review

19 December 2026 · Development research

## Research objective, hypothesis and controls

[Prospective design and acceptance criteria](PLAN.md). The [research guide](../phase20e/GUIDE.md) defines the shared controls, metrics, archive paths and reproduction environment.

## Implementation, evaluation and observations

**Partial development batch.** User confirmed the configured organization was on the Free plan. No paid fallback. Standardized Groq Responses openai/gpt-oss-120b requests capped at 1000 output tokens, store false and provider sampling defaults. See [procedure](README.md), [rubric](../phase19a/RUBRIC.md) and [technical table](snapshot/technical.csv). No gold labels entered the prompts. Adaptive inputs came from the frozen native arms. All conventional top-five rankings matched the Phase 16 archive.

The plan scheduled 55 questions times four systems. Caching byte-equivalent request objects yielded 169 distinct prompts, reduced from 220 slots. The 100-request allowance reported by the provider was insufficient even before token limits. The first request verified access. The rest rotated across categories. The 99th distinct attempt on q014 received HTTP 429 and Retry-After 2024 seconds. The worker stopped and no paid requests were made. A shared request counts once for usage and twice for its two assigned system slots.

|System|Returned / 55|Provider complete|Nonempty|Validator passes|Listed IDs|Exact quotes|
|---|---:|---:|---:|---:|---:|---:|
|Conventional|31|15|28|1|19|10|
|Original adaptive|31|14|30|0|13|3|
|Candidate|31|15|30|0|13|3|
|Source-free|32|32|32|16|0|0|

[Cost record](snapshot/cost.json) reports 123,323 input and 76,734 output tokens across 98 returned payloads. Request time including the failed attempt was 222.93 s excluding pacing. Confirmed free cost USD 0. Of 98 distinct responses, 62 were complete and 36 reached max_output_tokens. The first technical failure was a reference or directive for 37, invalid JSON or no text for 36, absent citations for three, absent limitations for three and terminal constraints for two. Seventeen passed. The 70 untouched payloads represent 93 slots, and the failed q014 payload accounts for two more slots. [Ledger](snapshot/ledger.csv) retains every slot. No results were imputed.

All arms returned payloads on 31 questions, including all six clarification cases. Only 27 had nonempty outputs for all arms. Zero had four technical passes. Among parsed citation arrays there were zero unknown IDs. Parser failures cannot be counted as perfect citations. Generated propositions, coverage of citations and legal correctness require human review. Prompt and context length, truncation and lower source-free formatting burden confound comparisons.

q033 conventional passed with two exact quotes, while both adaptive outputs failed the citation requirement. q042 had a verified literal quotation under each grounded system but failed prose restrictions. On q043 the candidate completed its response but failed the technical validator, while original and conventional truncated. Both adaptive outputs for q048 truncated. [Scripted clarification](../phase18e/scripted.csv) concerns factual state only. No user interaction or hosted follow-up quality was measured.



## Decision and limitations

Do not select a system on generated answer quality. Restore free capacity before any more calls. Use a new version for additional attempts. Preserve the current cutoff even on successful continuation. Never infer legal quality from a passing format check.

The two restricted reviewer sets contain 120 records each in independent random orders, including rejected nonempty outputs. Keep the key strictly separate. No review was sent. Use ratings.py privately with the restricted directory, two completed forms and a new output path for agreement and adjudication routing. Verify reviewer independence externally. The scheduled calibration hypothesis remains untested. These observations do not establish independent legal validity or generalization. Reviewer adjudication and a sealed evaluation remain outstanding.

## Reproduction and verification

From the repository root with the project interpreter, use the following commands. Write fresh outputs only to new destinations.

```powershell
& $py -B reports/phase19b/generate.py
& $py -B reports/phase19b/technical.py
& $py -B reports/phase20e/verify_snapshot.py
```

See the [cumulative regression record](../phase20d/checks/19b.log) and [integrity register](../phase20e/freeze.sha256). The checkpoints are cumulative retrospective checks. Hosted generation ran separately from local scoring.
