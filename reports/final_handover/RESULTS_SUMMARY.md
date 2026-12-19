# Reading the development evidence

## Search and placement

![Retrieval comparison](figures/retrieval.svg)

The initial [R36 table](tables/retrieval.csv) gives hybrid recall@5 of 83.33%, recall@10 of 91.67% and MRR of .673. On the separate D55 pilot these are the final retrieval and decision measurements.

|System|Pooled recall / precision|Own hits /62|All hit /52|Raw / dynamic / fixed|Calls|
|---|---|---:|---:|---|---:|
|Single five|75.96 / 17.69%|—|—|—|55|
|Single fifteen|91.41 / 7.44%|—|—|—|55|
|Original adaptive|80.13 / 16.59%|28|24|43 / 26 / 26|74|
|Selected repeated|82.24 / 16.87%|34|26|42 / 27 / 27|78|
|Repeated static five each|81.99 / 18.14%|35|26|39 / 27 / 28|64|
|Static original fifteen total|86.54 / 7.26%|29|25|43 / 27 / 26|60|
|Static repeated fifteen total|90.00 / 8.18%|38|29|42 / 28 / 27|64|

Equal 15/60 output and branch candidate volume applies to the two wide static arms and wide single retrieval on 52 questions. Conventional also searches three scope controls. Matching ceilings does not equalize calls or distinct IDs. In warmed adaptive runs the original and selected arms returned 465 and 500 records, 337 and 354 within-query unique records summed, with 1,860 and 2,000 candidate limits per branch. Elapsed times were 43.76 and 46.58 seconds. Static search times omit controller work. The [18A timings](../phase18a/REPORT.md) use different index loading.

## Two independent ways to move the score

|Frozen original traces, changed evaluator|Aligned|Mean recall / precision|Hits|Dynamic /55|
|---|---:|---|---:|---:|
|Exact|39|43.01 / 8.66%|28|26|
|Compatible|51|59.68 / 11.83%|39|35|
|Wording proxy|45|52.69 / 10.22%|34|32|
|Pool ignoring assignment|—|75.00 / 14.01%|48|40|

The original system answered 22 conditioned uncertainty cases and withheld one conditioned answer. Six externally dependent clarification cases were answered. Excluding those six gives 26/49 exact agreement. A permissive pairing can change credit without changing any action. The pool is a diagnostic upper bound. [Confusion counts](tables/matrices.csv) preserve the different target definitions.

**Change the planner instead, keeping exact matching.** Plans grew from 60 to 64 steps, reached objectives from 60 to 62, alignments from 39 to 45 and continuations from 56 to 57. Exact recall rose to 52.69% and precision to 10.38%. Under compatible matching recall rose from 59.68% to 69.35%. The same 52.69% in the wording row is a numerical coincidence.

|Question|Own hits before → after|What changed|
|---|---|---|
|q043|0 → 1|Capacity surfaced, but retries ended in uncertainty before assent and formation. The sole changed decision cost one raw match and gained one conditioned match.|
|q045|0 → 2|Statement and discovery were separated. Discovery already appeared in the original pool.|
|q047|0 → 1|Detention evidence moved to its own objective. Arrest evidence remained absent.|
|q051|0 → 2|Both IDs already existed somewhere. Specialization used the same two calls.|

Four of six gained hits used IDs already found elsewhere. q045 and q051 are related scenarios. The 51 other questions had unchanged paths. See the [case analysis](../phase18a/REPORT.md).

## Paired uncertainty

[Development analysis](../phase20d/REPORT.md) resampled whole questions, recomputing ratios with seed 1912 and 3,000 principal or 1,000 secondary draws. Values are percentage points with descriptive 95% percentile intervals.

|Selected minus original|Difference|Question interval|
|---|---:|---:|
|Exact recall|+9.68|+1.69 to +19.44|
|All steps hit|+3.85|0 to +9.80|
|Query recall|+2.12|0 to +5.38|
|Raw agreement|−1.82|−5.45 to 0|
|Dynamic and fixed agreement|+1.82|0 to +5.45|

Grouping by 32 shared-evidence clusters widened the exact recall interval to 0 through +22.22. These groups approximate dependence. See [contrasts](tables/contrasts.csv) for secondary intervals and descriptive discordance tests. They cannot correct development selection.

## Generation

![Separate validation outcomes on identical prompts](figures/matched.svg)

On q001, q043, q048 and q049, strict assignment counts were 2/16, 3/16 and 8/16. Distinct hosted passes were 2/13, 2/13 and 5/11 respectively. The last version added three local passes in this subset. q002 and q050 added four passes across eight assignments including two local. No accepted final-version output contained an answer. No live citation precision can be estimated for that version.

Across all scheduled questions in each version, [19B](../phase19b/snapshot/technical.csv) had 125 returned assignments, 120 nonempty, 76 normally completed and 17 valid. [19C.1](../hosted19c/REPORT.md) completed all 16 with valid schemas. [19C.2](../phase19c2/REPORT.md) completed 7/19 hosted assignments and 7/15 attempted distinct calls. The two adaptive systems shared some rejections. Eleven hosted assignments were rejected and conventional q050 stayed unattempted. Seven abstentions and five local responses passed all applicable checks. Of seven recoverable rejected drafts, five met the local schema, four also passed the canonical guard, and two used invalid primary NONE selections. The first 400 lacked a body. No diagnostic replay changed a verdict. [Version-specific tables](tables/comparison.csv) and [metered costs](tables/cost.csv) keep these scopes separate.
