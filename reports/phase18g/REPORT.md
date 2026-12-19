# Phase 18G · Integrated research configuration

19 December 2026 · Development research

## Research objective, hypothesis and controls

[Prospective design and acceptance criteria](PLAN.md). The [research guide](../phase20e/GUIDE.md) defines the shared controls, metrics, archive paths and reproduction environment.

## Implementation, evaluation and observations

[system.py](system.py) exposes conventional, original and candidate modes with injected retrieval. Conventional returns a single ranked list for common generation. Original and candidate return the native orchestrator result and validate resume context. The candidate uses the Phase 18A planner with all original runtime controls. Archived fresh paths are reused for identical arms. Injected retrieval replay checked all actions and statuses for 110 original and candidate paths. See the [architecture and workflow](../phase20e/GUIDE.md).

|Component|Disposition|Evidence|
|---|---|---|
|Repeated-objective planning|Include for study|39 to 45 aligned and 28 to 34 hit steps|
|18B allocation|Exclude|One additional control hit, none on repeated planner|
|Full 18C|Exclude|40 raw matches under either planner|
|Targeted 18C.1|Exclude|One fewer fixed match against 18A|
|18D budgets|Exclude|Pooled recall and raw regressions|
|18E screen|Exclude|One excess clarification|
|18F gate|Exclude|Three fewer raw matches|

Native to candidate exact recall rose 43.01% to 52.69%, complete own hits rose 24 to 26, continued objectives rose 56 to 57 and supported misses fell from eight to six. Raw agreement fell from 43 to 42. Dynamic and common fixed agreement rose 26 to 27. The new q043 capacity step prevented later steps from running. Requests rose from 74 to 78, candidate limits from 1860 to 2000 and observed times from 43.76 to 46.58 s. Conventional retrieval reached 75.96% query recall versus 80.13% and 82.24% respectively. Conventional action accuracy is undefined. [Phase H](../phase18h/REPORT.md) separates opportunity effects.



## Decision and limitations

Select repeated planning for development comparison under the one-net-loss tolerance. Neither experimental policy nor targeted rule qualifies. No default change.

Phase 18C.1 shows positive interaction for execution but a negative fixed-target contrast. Planner-only integration reuses existing execution code. Original native clarification still requires external facts. These observations do not establish independent legal validity or generalization. Reviewer adjudication and a sealed evaluation remain outstanding.

## Reproduction and verification

From the repository root with the project interpreter, use the following commands. Write fresh outputs only to new destinations.

```powershell
& $py -B reports/phase18g/system.py
& $py -B -m unittest discover -s reports/phase18g
```

See the [cumulative regression record](../phase20d/checks/18g.log) and [integrity register](../phase20e/freeze.sha256). The checkpoints are cumulative retrospective checks. Hosted generation ran separately from local scoring.
