# System boundaries and execution

The diagrams use Mermaid. The adjacent vector figures and prose remain readable without a Mermaid renderer. The frozen [system description](../phase20e/systems.json) records the original generation adapter. Later adapters have independent locks.

## 1 · Conventional reference

```mermaid
flowchart LR
 Q[Question] --> H[One hybrid search]
 H --> R[Top five unique sections]
 R --> C[Context with source labels]
 C --> P[Phase 8 native prompt]
 P --> A[Information or abstention]
 R --> F[Separate common evaluation adapter]
```

No step decomposition, retry or native action label. The reranker is optional and unused here. A wider list is an ablation only.

## 2 · Original adaptive implementation

```mermaid
flowchart LR
 Q[Question] --> X[Deterministic analysis]
 X --> O[Phase 14 plan]
 O --> S[Initialize execution state]
 S --> L[Active objective loop]
 L --> D[Action and evidence trace]
 D --> G[Separate generation adapter]
```

The system uses the typed planner introduced in Phase 10. Each generated step carries an ID, issue, objective, requirements, dependencies and retrieval query. The orchestrator owns progression. A completed plan is an answer decision even if no prose is generated.

## 3 · Selected research configuration

```mermaid
flowchart TD
 A[Query analysis] --> B[Build native plan]
 B --> C{Single eligible family with distinct facets?}
 C -->|No| D[Keep original]
 C -->|Yes| E[18A ordered repeated objectives]
 E --> F[Native state and step loop]
 D --> F
 F --> G[Native evidence and decisions]
```

![Frozen component view](figures/architecture.svg)

[18G mode selection](../phase18g/system.py) is opt-in. The expansion retains the question and orders explicit facets with backward dependencies. The checker, allocator, retry bounds, fact inputs and action policy stay native. No 18B, 18C, 18C.1, 18D, 18E or 18F treatment is selected. Static searches bypass adaptive stopping for comparison only.

## 4 · Evidence and reasoning

```mermaid
flowchart LR
 S[Active search text] --> B[BM25]
 S --> V[BGE cosine]
 B --> H[Rank fusion by ID]
 V --> H
 H --> M[Merge first occurrences within step]
 M --> R[Requirement and conflict checks]
 R --> E[Support IDs, gaps, status, reasons]
 E --> N[Next action]
 N -->|Widen same step| S
```

Keep original call, rank, branch scores and source metadata. Initial output/candidate limits are 5/20, then 10/40 and 15/60. The pool used to evaluate query availability cannot retroactively support an earlier step.

## 5 · Execution state

```mermaid
stateDiagram-v2
 [*] --> Planned
 Planned --> ScopeExit: no steps
 Planned --> Active: first objective
 Active --> Stopped: explicit stop
 Active --> Pending: explicit missing facts and allowance
 Pending --> Active: matching reply and context
 Active --> Active: eligible retry or next step
 Active --> Complete: supported last step
 Active --> Uncertain: exhausted or unresolved
 ScopeExit --> [*]
 Stopped --> [*]
 Complete --> [*]
 Uncertain --> [*]
```

![Archived workflow](figures/workflow.svg)

Stop takes priority, then missing user facts. Only one clarification is allowed. Support advances. Partial or unsupported evidence may widen. Uncertain evidence can retry for no evidence, missing required evidence or low retrieval support when budget remains. Other uncertainty ends execution. Pending is resumable and yields clarification at observation time. There is no automatic detector in the selected path.

## 6 · Separate generation versions

```mermaid
flowchart TD
 I[Control, question and available evidence] --> B[19B Responses API / 1000 tokens]
 B --> J[Model JSON, IDs and literal quotes]
 J --> V[19A strict validator]
 I --> C[19C.1 strict schema / 2048 low effort]
 C --> K[Model points, spans and limitation]
 K --> R[Deterministic quotes and legacy guard]
 I --> T{19C.2 fixed terminal?}
 T -->|Yes| L[Local terminal template]
 T -->|No| H[Strict answer or abstention / 2048 low effort]
 H --> M[Validate slots and preserve cautions]
 L --> D[Derive mandatory limitation]
 M --> D
 D --> R
```

All hosted comparisons used GPT-OSS 120B. Source-free memory cannot cite. In 19C.2 an answer has one direct point, one explanation and up to two conditions. Grounded points require a primary span. Secondary spans are optional. Only supplied labels and exact slices are rendered. Provider failures remain failures, including locally valid diagnostic text.

## 7 · Evaluation separation

```mermaid
flowchart LR
 Q[Development question] --> T[Frozen runtime traces]
 T --> P[Query union]
 T --> A[One-to-one alignment]
 G[Annotations] --> A
 G --> P
 A --> H[Own hits and recall]
 H --> C[Conditioned targets]
 G --> U[Raw targets]
 T --> D[Actions]
 D --> Z[Paired scoring]
 C --> Z
 U --> Z
 T --> V[Separate technical output audit]
 V --> W[Blinded legal review pending]
```

Runtime has no gold input. Use the original conditioned target for fixed contrasts. Reviewer mappings require Stage A lock before seeing evidence. Confirmation needs a separate independent sample.
