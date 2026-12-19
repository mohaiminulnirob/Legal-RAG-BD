# Evidence register and selection logic

|Question|Observation on the pilot|Decision|
|---|---|---|
|Does decomposition help retrieval?|At equal 15/60 total budgets, repeated static planning improves query recall from 86.54% to 90.00% over the original static plan but falls below 91.41% single pass.|Retain the repeated planner for research, restrict claims to coverage.|
|Does the adaptive controller improve all endpoints?|Native repeated execution gains three raw matches over static five-per-step, but yields one fewer hit, one fewer common fixed match and 14 more calls.|Mixed. Preserve both comparisons.|
|Does sharing evidence resolve missing objectives?|Phase 18B found mostly absent recipients.|Exclude cross-step allocation.|
|Does stronger sufficiency reliably reject unsupported answers?|Full C loses raw matches. Targeted support recovers q043 but changes the expected dynamic outcome.|Exclude both. Review q043 independently.|
|Can retrieval cost fall without loss?|Corrected bounded replay saves candidate volume but loses pooled recall.|Reject under stated criteria.|
|Can explicit factual cues detect clarification?|Seven flags, six expected and one extra. Concept coverage incomplete.|Promising development signal. No legal validation.|
|Can dual-rank confirmation prevent unsupported decisions?|Two fewer proxy errors and three fewer raw matches.|Exclude.|
|Does action agreement establish better written answers?|The output format, truncation, quotes and source metadata introduce separate failure modes.|No. Require independent assessment.|
|Does the result generalize?|No protected independent sample was used.|Unknown.|

The implemented architecture includes query analysis, structured planning, stateful retrieval, per-step evidence assessment, bounded retries, explicit user-fact handling, uncertainty and conditional generation. The strongest technically supported effect concerns evidence allocation to generated objectives through planning. The study does not demonstrate a universal improvement, deployment safety, priority over existing research or a causal effect of planner decomposition independent of every retrieval opportunity. A useful secondary observation is that alignment and outcome conditioning change measured results. Numerical thresholds in these development plans were set with prior knowledge of this pilot.

## Failure review priorities

1. Have independent reviewers inspect q043 objective equivalence before seeing the richer pool. Review capacity support and the downstream conditionality of q043 separately.
2. Check q045 and q051 where increased own evidence can coexist with an answer against an uncertainty label. Review alternate evidence and assumptions.
3. Verify the coverage and scope of the two disputed section labels before using displayed citations.
4. Review all added and missed fact concepts including the q026 unnecessary request. Do not transfer annotations into runtime.
5. Separate token truncation, model format errors, technical validator rejection, lack of entailment and actual legal error. Adjudicate failures and ambiguous exclusions before estimating quality.
6. Establish an independently sealed evaluation and prospectively select its primary outcome before accessing any test results.
