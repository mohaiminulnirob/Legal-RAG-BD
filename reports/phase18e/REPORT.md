# Phase 18E · Autonomous factual screening

19 December 2026 · Development research

## Research objective, hypothesis and controls

[Prospective design and acceptance criteria](PLAN.md). The [research guide](../phase20e/GUIDE.md) defines the shared controls, metrics, archive paths and reproduction environment.

## Implementation, evaluation and observations

facts.py screens English application cues and documentary condition words after native execution. It records absent, present, ambiguous and contradicted states, source IDs, targeted requests and at most one reply round. A lookup bypass avoids some unnecessary questions. Scope, empty evidence and record conflicts are distinct states. Ambiguous intent beyond these heuristics remains unresolved. No detector sees expected outcomes or required facts. Screening 55 traces took about 8 ms with documents already loaded and required no searches or LLM calls.

The original system asked zero questions. The terminal overlay asked seven, covering q039, q041, q048, q052, q053 and q054 plus q026. Question precision was 6/7, recall 6/6, unnecessary requests 1/49 and misses 0/6. Raw agreement rose from 43 to 48, dynamic and fixed from 26 to 32. Fixed uncertainty predicted answer fell from 22 to 21. The extra q026 request concerned contract terms on a doctrine question.

[Scripted continuation](scripted.csv) preserves question and evidence. All seven supplied reply sets cleared the lexical screen and all seven unknown replies ended uncertain. This tests state handling only. The post hoc concept crosswalk matched 9/11 requested concepts against 15 annotated fact entries (81.8% precision, 60% recall proxy). Matching sequence to initiation or a bundled concept to part of a multi-fact label can overcredit. q054 missed competence and consideration. q053 shows a risk of clarifying without adequate documentary support.



## Decision and limitations

Keep isolated. One unnecessary clarification violates the selection rule. Legal materiality, targeting accuracy and genuine continuation quality remain unmeasured.

The scripted English snippets are synthetic. The terminal overlay cannot establish end-to-end execution gains. English regexes can mishandle negation or implicit facts. No learned extractor was introduced. These observations do not establish independent legal validity or generalization. Reviewer adjudication and a sealed evaluation remain outstanding.

## Reproduction and verification

From the repository root with the project interpreter, use the following commands. Write fresh outputs only to new destinations.

```powershell
& $py -B reports/phase18e/screen.py
& $py -B reports/phase18e/interactions.py
```

See the [cumulative regression record](../phase20d/checks/18e.log) and [integrity register](../phase20e/freeze.sha256). The checkpoints are cumulative retrospective checks. Hosted generation ran separately from local scoring.
