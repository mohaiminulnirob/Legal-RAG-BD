# Independent benchmark review protocol

**Status: prepared, no reviews received.** The aim is to assess whether the plans address the same legal objectives, then evaluate the evidence and response requirements. Keep this exercise independent from model development. Record any prior exposure to these traces, assessment outcomes or sensitivity results.

## Coordinator

Recruit two independent reviewers with Bangladesh legal-domain expertise. Record qualifications, conflicts, relevant language coverage and the legal reference date chosen for the review. The pilot has no established independent reference judgment. Give each reviewer separate working copies. Preserve originals, including the blank CSVs. Use UTF-8 and quote free text in CSV. Do not circulate the analysis report, results tables, analyst notes or the other reviewer's decisions before locking A.

1. Release only [A objectives](export/A_objectives.html), [A form](export/A_form.csv) and these instructions. The static page works offline. A contains no outcome scores, chunk IDs, retrieved evidence or suggested pairings. It does disclose which plan is generated and the issue labels. This is evidence masking, not complete blinding.
2. Collect dated A copies, record their SHA-256 hashes and lock them before releasing B. Retain both independent judgments. Resolve disagreements through an independent adjudicator using only A materials. Record the original judgments, final decision, rationale and unresolved cases. If screening reviewers saw B early, declare the exposure and obtain a fresh independent assessment where possible.
3. Release [B evidence](export/B_evidence.html) and [B form](export/B_form.csv) only after alignment adjudication. B contains the benchmark rationale, original matching disagreements and both retrieval paths. It supports annotation review, not a blinded comparison of retrieval quality. Keep changes suggested by B in a separate ledger.
4. Report pre-adjudication agreement on exact system ID or no match, including the unmatched category. Separately summarize relation labels, uncertain decisions and scope exclusions. Record numerator and denominator. Resolve conflicts over one-to-one use jointly within each query. Never use a resulting score to settle an alignment.

## A · Objective equivalence

Read each question first. Before expanding the plans, write the independent issues, necessary facts and dependencies. Then compare each expected objective E against all generated steps S in that question. Wording of generated objectives comes from frozen planner templates. IDs are local to each plan. Equal numbers need not correspond. Judge the legal task, legal relationship, relevant actors, scope, conditions, remedy or procedural stage and any dependencies.

Use one form row per expected step. The three scope rows cover cases with no expected step. Record reviewer code, ISO date, independent issues, system ID if paired, relation, confidence (high, medium or low), a short reason and missing or extra objectives. Use the following relations.

| Relation | Decision |
|---|---|
| equivalent | Same legally material task in context. Enter one system ID. Explain why a broader or narrower label does not change the task. |
| partial | Overlap with a material omission or additional condition. Describe candidate IDs in the reason. Leave system ID blank. |
| different | The legal question, required task or scope differs materially. Leave system ID blank. |
| missing | No plausible system step. Identify the missing objective. |
| ambiguous | Wording or dependencies do not support a unique pairing. Describe alternatives without forcing a match. |
| scope_in / scope_out / scope_uncertain | Use on scope rows only. Explain the inclusion decision. |

For primary alignment, one E may pair to at most one S and vice versa. A merged or split objective needs a separate note. Record competing pairings, including repeated issues. Do not give duplicate credit. Do not assume equal issue types are equivalent. Review every existing match as well as disagreements.

Questions to consider include whether a provision request identifies an offence or asks about its elements, whether compensation and punishment are distinct tasks, whether a procedural trigger differs from the substantive offence, and whether multiple confession, contract or arrest questions require distinct determinations. State when the facts are too sparse to tell.

## B · Evidence and benchmark quality

Use one row per question. Review the annotated IDs, all retrieval calls in rank order, final adaptive union and the linked section library. Use the browser Back command to return from each section. If two metadata versions appear, compare them and verify the correct reference independently. Chunk suffixes are record identifiers and may differ from a legal section number.

For each objective, identify necessary provisions, sufficient alternatives, exceptions, cross-references, missing legal context, dates, applicability and version issues. Verify against authoritative materials independently and record citations, access dates and relevant version dates. Local excerpts alone do not establish the law in force. Record whether each cited and returned item is necessary, alternative, partial, irrelevant or indeterminate. Include source IDs and call ranks in retrieved_support_by_step. State whether an isolated section can support a response or multiple provisions must be read together.

Record omitted facts and whether the question itself reveals their absence. Choose answer, clarify, uncertainty or out_of_scope with a rationale. Distinguish support for a general statutory statement from support for applying it to an individual situation. Report conflicts, disputed annotations and alternative provisions separately. Do not revise the locked A decisions after seeing evidence. Any revised interpretation belongs in a future version with explicit provenance.
