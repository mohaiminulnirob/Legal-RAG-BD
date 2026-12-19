# Matched technical comparison

Use [assignments](assignments.csv) for the individual judgments, [comparison](comparison.csv) for measured denominators, [request costs](cost.csv) for elapsed seconds and usage, and [provider diagnostics](provider_errors.json) for rejected drafts. All systems used the same development questions within a cohort. The versions used different wire formats. Never pool them.

![Strict results for four repeated questions](matched.svg)

## Repeat cohort only

|Version|Normal completions, hosted assignments|Provider completions, distinct|Strict passes, all assignments|Strict passes, distinct hosted|Local passes|
|---|---:|---:|---:|---:|---:|
|19B|12/16|10/13|2/16|2/13|0|
|19C.1|16/16|13/13|3/16|2/13|0|
|19C.2|5/13|5/11|8/16|5/11|3|

For 19C.2 every arm passed 2/4. Conventional and memory each contributed two hosted abstentions. Original adaptive contributed one hosted abstention and one local scope response. The candidate contributed only two local responses. None of these eight passes contains a substantive answer. The change in pass counts cannot demonstrate better answer quality. All q048 requests were rejected. q001 only received an accepted memory abstention. q043 only lost memory and q049 passed in all arms.

The distinct repeat costs were 20,389 tokens including 4,934 reasoning tokens in 35.972 seconds for 19B and 21,616 including 966 in 11.824 seconds for 19C.1. The five metered 19C.2 returns accounted for 9,976 including 177. Eleven attempts took 46.498 seconds, including six unmetered errors. No token-saving estimate follows. All used Free capacity. Provider wait time is excluded from latency when it is the explicit delay between calls. Wall-clock request durations include network time. Shared calls are charged once.

## Reading the tables

* Each unit named by arm counts scheduled assignments. single means conventional, control_original means original adaptive, experimental_original means selected adaptive and memory means LLM-only. requests deduplicates hosted inputs within each version. A local response has no provider denominator. Missing values denote inapplicability or absence of a result, never success. Completion counts all required hosted calls including failures. Strict passes count against all slots in the row.
* 19B had no comparable constrained schema. Its schema column is a retrospective shape screen for exact keys, field and container types, passed by 10/16. Its trace measure checks nonempty citation obligations, paired IDs and literal quotes (3/8). Its state screen is restricted to parsed, typed terminal responses with no claim text (0/2). These diagnostics differ from the unchanged historical acceptance criterion.
* 19C.1 used broad, independent arrays and model-selected limitations. Schema passed 16/16, grounded point selections resolved 7/7 and terminal shape plus allowed-action checks passed 12/16. These screens omit failures such as prohibited prose or a wrong disclaimer. The [offline audit](ROOT_CAUSES.md) isolates the contribution of the mandatory code.
* 19C.2 counts JSON only for normal returns. Schema includes all required fields and closed outcome-specific objects, including the local templates in assigned counts. Assembly maps each field and preserves selected cautions. Consistency checks allowed outcomes. The original_guard column runs the unchanged 19C.1 checker with its 19A backstop on canonical values, prior to the additional reference, exact-slice and limitation assertions. The original wire schema cannot score the new wire format directly. A provider-rejected draft has no assembly or acceptance credit even if it passes a local diagnostic. No legal correctness metric has been collected.
* traceable covers applicable grounded responses only. Zero applicable answers means no estimate. Point-level lexical overlap is a weak support indicator. Even exact excerpts can be irrelevant, as the synthetic unsupported-content test illustrates. Metadata currency, coverage of exceptions, outcome appropriateness and factual adequacy require independent review.
* The extra cohort is q002 and q050. Only 19B and 19C.2 cover it. The all group is the six-question union. Version-specific cache sharing, repeated questions, known failure cases, changed routing and output constraints preclude causal or confirmatory inference. The pilot did not rerun retrieval or alter any reasoning decisions.
