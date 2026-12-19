# Phase 19B failure analysis · 19 December 2026

[audit.py](audit.py) rebuilt the request SHA-256 from each complete request, checked the 220 ledger assignments and paired all 99 attempt markers with their result files. The [diagnostic ledger](failure_ledger.json) uses 169 distinct requests for cost and failure attribution. That includes 98 responses, one HTTP 429 and 70 untouched requests. No output was generated for the latter 71. First-error replay reproduced the [historical results](../phase19b/snapshot/technical.csv). The [multilabel counts](failure_totals.json) below may overlap.

## Provider budget and serialization

|Distinct responses|Completed|Incomplete|
|---|---:|---:|
|Count|62|36|
|Median prompt tokens|247.5|1949|
|Median total output tokens|614|1000|
|Median reasoning tokens|260.5|653.5|
|Median other output tokens|366.5|346.5|
|Median request seconds|1.78|2.67|
|Parseable JSON objects|62|0|

All 98 responses reported medium reasoning effort. Every incomplete record explicitly reported max_output_tokens and exactly 1000 completion tokens. Reasoning consumed 23,338 of the 36,000 incomplete output tokens. Seven cases used at least 900 reasoning tokens. Of the incomplete outputs, 32 contained malformed text and four were empty. The service returned 36 truncated results even though the request itself succeeded. The distinct HTTP 429 was a separate capacity failure. All 32 source-free outputs completed. The 36 truncations were grounded. Source size, task, requested quotations and reasoning length are confounded. Completed outputs reached 995 tokens, and truncated lengths are censored. Doubling the ceiling is a hypothesis and cannot guarantee completion. Do not count hidden reasoning as visible answer text.

## Diagnosis by layer

|Layer|Evidence and interpretation|
|---|---|
|Generator and field contract|Every parseable object included the required keys. Eighteen had wrong types. Arrays appeared in missing_facts 16 times, conditions 15 and limitations once. Three had empty limitations. Absent fields in truncated answers cannot be diagnosed reliably. The old prose prompt left model-produced structure unconstrained.|
|Parser|All 62 completed payloads parsed, including with duplicate-key detection. No malformed payload had a recoverable outer code fence. No evidence that an otherwise valid completed response was lost to the old JSON parser. It could silently collapse duplicate names or accept nonfinite constants in other inputs.|
|Validator|The original first-error counts were 37 reference-or-directive, 36 invalid JSON or empty, three uncited, three missing limitations, two terminal violations and 17 passes. A single conditional grouped field type and reference failures. The 37 comprise 24 prose reference matches and 18 wrong types, with five overlapping. No separate directive match was found. Short-circuiting obscured other defects.|
|References|Of the 62 objects, 19 used a section or article number present in a supplied label and five used a number absent from the labels. Four of the latter were source-free. q008 single pass had an unmatched number. Number agreement ignores identity of the Act and cannot establish correctness. Titles and numbering inside an excerpt can differ from its label. A reference-format violation need not be an invented provision.|
|Citation and quotation generation|There were six grounded nonempty prose objects without citations by the old content rule, including refusals or scope messages. These are technical flags. Of 32 distinct-response citation occurrences, zero had an unknown ID, 13 passed exact quote checks, two differed only by whitespace, 16 were nonliteral and one missing or too short. Fourteen objects had at least one quotation defect. The validator was right to reject unverifiable quotes.|
|Renderer|19A appended trusted labels only after validation. It required model-copied quotations and returned a global list without per-point links. There is no evidence that it altered an exact quote into a mismatch. Source metadata can itself be unreliable. The new renderer cannot fix that.|
|Terminal policy|Three completed uncertainty and two completed scope responses contained nonempty information, including q043 candidate. Only two surfaced as terminal first failures. The old test covered information alone, so other fields could carry claims. A nonempty refusal is not necessarily a substantive violation. No archived autonomous clarification path was available.|
|Protocol|Shared prompts couple the two adaptive arms. Source-free prompts lack citation duties. The pilot evaluation must keep the arms and their actual denominators separate.|

q033 conventional passed with two literal quotes while the shared adaptive response lacked citations. q042 had a literal quotation but prohibited prose references. q048 adaptive was truncated. These examples diagnose technical paths only. No independent judgments exist.

## Comparability

The legacy checker still accepts 17/98 returned payloads, including 16 source-free and one conventional response. The new transport parser accepts the 62 completed JSON objects at the syntax stage and refuses all 36 incomplete ones. Applying a different wire schema to old answers as a performance test would conflate format conversion with generation. There is no measured new hosted pass rate. Synthetic results are regression evidence only.
