# Legal-RAG-BD | Research handover

**19 December 2026 · Development research closed.** The team measured where retrieved statutes appeared in a reasoning plan. The selected research variant placed an annotated record on six more expected objectives. Only four questions changed. Neither reliable answer production nor superior legal judgment was established.

## How the research questions evolved

1. **Build a searchable collection.** September ingestion assigned persistent record identities to contextualized Bangladesh legislation. Separate lexical and semantic indexes enabled inspection of source, rank and provenance. The [implementation history](history/PROJECT_STATUS.md) records the original build and the parallel v2 label work. The evaluated systems retained the original index.
2. **Choose the retriever.** On 36 development questions equal-weight hybrid fusion led four retrievers. A later [48-setting sweep](../../data/benchmark/ablations/2026-09-20/REPORT.md) located better development scores at higher depth. The control stayed fixed, avoiding a second selection on this small set.
3. **Move beyond a single prompt.** Phase 8 provided a conventional comparison. Phases 9–14 added case analysis, typed objectives, evidence assessments, bounded decisions, clarification and execution state. Phase 15 annotated a separate 55-question pilot. Phase 16 compared retrieval and action traces without rating answer prose.
4. **Explain an apparent contradiction.** [17A](../phase17a/REPORT.md) repaired the copied environment and audited the corrected trace. [17B](../phase17b/REPORT.md) found annotated evidence somewhere for 20 of 34 missed objectives. [17C](../phase17c/REPORT.md) showed that changing the matching rule alone altered coverage. [17D](../phase17d/REPORT.md) separated blind mapping from evidence review and prepared independent adjudication.
5. **Test the bottlenecks.** Phase 18A allowed separate objectives of the same type. B tested evidence placement with retrieval held fixed. C and C.1 tested broad and narrow support rules. D reduced search budgets. E and F tested fact and decision screens. [18G](../phase18g/REPORT.md) retained only the planning change. [18H](../phase18h/REPORT.md) showed that static searches remained competitive.
6. **Separate decisions from generated answers.** 19A established common output and review contracts. 19B stopped partway through a hosted batch. During consolidation, 20A–E prepared custody, confirmation design, paired analyses and technical archives. The [early quota block](../resume19c/REPORT.md) was superseded by the [19C.1 pilot](../hosted19c/REPORT.md). Reliable parsing still left strict validation failures.
7. **Close generation.** [19C.2](../phase19c2/REPORT.md) moved predetermined fields and terminal responses into software. Seven normal hosted returns all abstained. Eight requests failed and quota prevented the last call. The missing call cannot restore universal completion. Neither full 19C schedule was executed. No new architecture or hosted work is proposed.

## Where to start

|Need|Read|
|---|---|
|Data, methods and metric definitions|[Methodology](METHODOLOGY.md) and [architecture](ARCHITECTURE.md)|
|Decisions, denominators and costs|[Experiment register](EXPERIMENT_REGISTER.md) and [results](RESULTS_SUMMARY.md)|
|What the research supports|[Contributions](CONTRIBUTIONS.md) and [limitations](LIMITATIONS.md)|
|Custody, genuine reviews and release conditions|[Human validation](HUMAN_VALIDATION_GUIDE.md) and [readiness](MANUSCRIPT_READINESS.md)|
|Audit evidence without inference|[Reproducibility](REPRODUCIBILITY.md) and [source inventory](tables/sources.csv)|
