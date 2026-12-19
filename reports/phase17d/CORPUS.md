# Section metadata investigation

18 December 2026 · Review evidence only. Both processed corpora, chunk IDs, indexes, annotations and evaluator remain unchanged.

## Findings

The primary source was the Legislative and Parliamentary Affairs Division's [Bangladesh Penal Code, 1860, Act XLV, Chapter XVI](https://bdlaws.minlaw.gov.bd/act-11/act-chapter-print-19.html). The government publication places murder under [section 300](https://bdlaws.minlaw.gov.bd/act-print-11/section-print-3160.html), with the [exceptions and illustrations](https://bdlaws.minlaw.gov.bd/act-print-11/section-print-3161.html) preceding section 301. The [full official Act](https://bdlaws.minlaw.gov.bd/act-print-11.html) supplies the numbered section 301 text. A historical [WIPO Lex consolidation](https://www.wipo.int/wipolex/en/legislation/details/11177) corroborates that ordering. The latter is not a current-law reference.

| Local chunk ID | Original label | v2 label | Source comparison and proposed review note |
|---|---|---|---|
| act_act-print-11_section_0342 | 342 | 300 (Exception 1) | The 4,374-character local body begins with the first exception and contains headings for **Exceptions 1 through 5**, including illustrations. It ends with the illustration following Exception 5. The v2 parent is consistent, but a first-exception-only citation understates the chunk's extent. Candidate display scope is section 300, Exceptions 1–5 and associated illustrations. Verify individual pinpoints before use. |
| act_act-print-11_section_0343 | 343 | 301 | The 427-character body begins with an extra period followed by 301. Its opening, subject and ending correspond to the official section on death of someone other than the intended person. The v2 label agrees with that numbering. |

Sections 342 and 343 concern wrongful confinement in the [official chapter](https://bdlaws.minlaw.gov.bd/act-11/act-chapter-print-19.html). The identity of the original labels with positional suffixes suggests a possible numbering fallback, but the generating history was not established. Do not infer section numbers from suffixes.

## Reconciliation and impact

The [review package generator](../phase17c/package.py) compared the nine displayed fields for the 274 distinct referenced IDs from both local legal_sections snapshots. Only section_id differed for these two records. Both versions of each local text are equal across snapshots. The source comparison was a numbering and scope check, not a full transcription audit or legal judgment on the pilot questions.

Affected references occur in q002, q003, q005, q041 and q052. The first chunk appears among annotated IDs for q041 and q052. The stored ID metrics remain unchanged. No inference is made about how a future reindexing would affect rankings. The [Stage B library](../phase17c/export/B_evidence.html) displays both versions. Reviewers should verify paragraph boundaries, statutory version and effective date, then record proposed citation corrections separately. Any approved correction needs a new version, a provenance record, citation regression tests and a measured reindexing comparison before deployment.
