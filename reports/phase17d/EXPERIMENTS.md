# Controlled experiment plan

**Proposals only. No architectural change was implemented or tested.** Counts motivate hypotheses from the [failure analysis](../phase17b/REPORT.md) and [scoring sensitivity study](../phase17c/REPORT.md). They are development observations.

## Controls and decisions

Use the frozen Phase 14 adaptive configuration as the architecture control and Phase 8 as a contextual retrieval reference where applicable. Preserve exact Phase 16 scoring for continuity. Use independent, evidence-masked mapping and reviewed evidence alternatives for the new primary analysis. Fix corpus and model revisions, normalization, seed lists, provider/model parameters, prompts, hardware, caching policy and query order or paired counterbalancing. Capture call IDs, ranks before and after fusion, attached IDs, assessments, actions, latency, tokens, cost and failure state in separate versioned outputs. Do not pass reference IDs, labels or adjudicated decisions to a deployable arm.

Keep all six comparisons separate. Introduce a single factor in each. Use frozen replay for local mechanisms and separately confirm downstream effects on a paired end-to-end run before promotion. If a changed plan produces new steps, reviewers align both anonymized plans independently before seeing ranks. No unchanged-control mapping may be assumed valid for a changed plan. Evaluate with fixed, reviewed task labels. Treat retrieval-conditioned outcome accuracy as a diagnostic because a different retrieval result can change its target.

**Proposed common gate.** Pre-register numerical minimum benefits and noninferiority margins with reviewers before any holdout access. Starting design values are a 3 percentage point absolute primary rate improvement for comparisons 1, 2, 3, 5 and 6, and a 15% cost reduction for comparison 4. These are proposals, not empirical thresholds. Require the point estimate to meet the declared margin and a family-clustered paired interval to exclude no benefit after multiplicity adjustment. Use six prespecified primary tests with Holm correction at 0.05 and compatible simultaneous bounds, or conservative Bonferroni bounds. Require upper confidence bounds for increased unsupported-answer rate and lost justified-answer coverage to stay within 1 and 2 percentage points respectively. Unless cost is the primary endpoint, cap mean calls and p95 latency increases at 10% each. Confirm no new critical unsupported recommendation after blinded review. A failed gate blocks promotion. Missing precision, contaminated inputs or unresolved high-risk judgments yield an inconclusive result. Do not select a winner on the pilot.

### 1. Repeated-objective reasoning planning

- **Hypothesis.** Distinct same-type steps improve coverage of separate objectives, motivated by q043, q045, q047 and q051.
- **Contrast.** Change only the planner's ability to emit multiple distinct objectives of one type. Hold total query-level retrieval budget constant and retain an unchanged single-issue control stratum. Record any reallocation.
- **Primary.** Proportion of reviewed repeated-objective queries with all required objectives independently aligned one-to-one. Secondary measures include reviewed step hit, redundant steps, unmet dependencies and call volume.
- **Confounders and acceptance.** Longer plans, vague repeated wording and extra calls can inflate coverage. Apply the common gate and require no more than 2 points loss of complete coverage on single-issue controls. A duplicated objective cannot earn extra credit.

### 2. Evidence attribution

- **Hypothesis.** Assigning available records to the correct planned objective can improve usable support without obtaining new records. Phase 17B found 20 missed steps with evidence elsewhere, only one of which was already aligned.
- **Contrast.** Fix plans, reviewed alignment, retrieved IDs, text, rank and attachment budget. Vary only within-query assignment using runtime-visible information. Compare with existing attachment logic. Unrestricted pooling remains diagnostic.
- **Primary.** Proportion of aligned objectives with a complete reviewed evidence group attached. Report irrelevant attachments, recall, precision, unsupported transfers, duplicates and unaligned objectives separately.
- **Confounders and acceptance.** Shared provisions may legitimately support several tasks. Blind reviewers to arm identity. Require the common gate, identical retrieval volume and no more than 2 points loss in attachment precision. Do not infer generalization if few transferable cases exist.

### 3. Evidence sufficiency assessment

- **Hypothesis.** More specific requirement checks reduce false support without penalizing valid alternatives. Eight matched misses were assessed supported and q038 was uncertain despite an ID hit.
- **Contrast.** Replay identical plans and attached text. Change only one requirement rule, registered before testing. Keep downstream policy fixed. Evaluate a separate future punishment-specific rule as exploratory.
- **Primary.** Reduction in supported classifications among independently judged insufficient evidence sets. Also measure supported classifications among sufficient sets, uncertain rate and errors by requirement.
- **Confounders and acceptance.** Incomplete reference IDs, truncated provisions and factual insufficiency can resemble document insufficiency. Review those dimensions separately. Apply the common gate and cap lost sensitivity on sufficient sets at 2 points.

### 4. Retry and candidate budgets

- **Hypothesis.** Reducing unnecessary retries can lower cost while preserving useful evidence. Only one matched objective first gained a hit after retry in the pilot.
- **Contrast.** Primary arm changes only retry allowance against the original two-retry limit, retaining the same first search and unchanged settings for calls still made. In a separately preregistered secondary comparison vary candidate depth alone with return cutoff fixed. Do not combine interventions.
- **Primary.** Relative reduction in mean retrieval work per query using summed candidate limits across calls as a prespecified proxy. Report actual candidates scored, calls, latency, unique gold gains per call, evidence completeness and failures. Require measured runtime or cost corroboration.
- **Confounders and acceptance.** Difficult queries self-select for retries. Compare all assigned queries in pairs, including zero-call cases. Control cache state and concurrent load. Require the cost gate and an upper bound of 1 point on lost complete evidence coverage. Never declare efficiency from candidate limits alone.

### 5. Missing-fact detection

- **Hypothesis.** Query-only identification of material missing facts improves targeted clarification. Six pilot cases required externally annotated information.
- **Contrast.** Compare unchanged input handling with one query-only detector feeding the existing policy. Keep evidence and decision rules fixed for replay. A separate oracle-facts ceiling is explicitly labeled and excluded from deployable results.
- **Primary.** Proportion of independently reviewed clarification-required queries receiving a relevant first clarification. Also measure unnecessary questions on complete inputs, omitted critical facts, user turns and abstentions.
- **Confounders and acceptance.** Some facts cannot be detected from the query. Stratify by observability and keep hidden facts out of prompts. Apply the common gate and cap added unnecessary clarifications at 2 points.

### 6. Next-action policy safeguards

- **Hypothesis.** A single continuation guard using observable unresolved requirements reduces unsupported answer decisions.
- **Contrast.** Freeze plans, assessments, fact signals and available actions. Change only the final continuation rule. Do not expose expected steps or evidence IDs. Compare terminal effects separately from immediate replay decisions.
- **Primary.** Reduction in independently assessed unsupported answer decisions per assigned query. Secondary measures include justified answer coverage, inappropriate uncertainty, repeated clarification and termination.
- **Confounders and acceptance.** Blanket abstention, shifted query mix and upstream support errors can mimic safety gains. Apply the common gate including answer coverage. Review every new critical regression before considering rollout.

Archive null and negative results. Any interaction study needs a new hypothesis, budget and untouched confirmation families.
