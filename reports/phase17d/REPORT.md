# Phase 17D technical verification

18 December 2026 · **Technical preparation complete. Human review, adjudication, calibration with an independent mapping and architecture experiments remain pending.**

## What is ready

- [Processing and agreement](review.py), [coordinator CLI](workflow.py) and [workflow instructions](WORKFLOW.md) accept the original Stage A and B CSV formats, produce normalized private JSON records and pair original forms for pre-adjudication agreement. The comparison output identifies categorical differences and other differing fields for human review. The importer records source digests. Each comparison checks distinct reviewer codes.
- [Release schema](mapping.schema.json) and runtime checks define complete A and B records, with a distinct adjudicator, dated rationale and semantic version. A contains mappings. B references the A digest and cannot overwrite it. Exclusive file creation prevents accidental replacement. Trust depends on independent retention of a signed hash register, original CSVs and secure storage. These controls are tamper-evident relative to a trusted digest. They cannot certify qualifications, independence or legal correctness.
- [Rescoring](rescore.py) requires a matching external digest and reconstructs the A release from its three normalized submissions, verifying all keys, links and provenance. It runs the prior verification chain before scoring. Non-equivalent steps remain unaligned and score zero. Scope objections are logged, not imported into the frozen labels. Reports include step-level and query-level original and revised values, alignment coverage, gains, losses, confusion counts and the information-comparable subset. It never incorporates B evidence corrections into pilot scoring.
- [Metadata investigation](CORPUS.md) documents statutory cross-checks and a scope issue in the v2 description of chunk 0342. No data corrections were applied.
- [Held-out protocol](HELD_OUT.md) and [six controlled experiment proposals](EXPERIMENTS.md) define sampling, contamination checks, paired controls, primary endpoints, confounders, safety criteria and statistical gates. Numerical thresholds are proposals requiring prospective review. No held-out set was created.

## Package preflight

| Check | Result |
|---|---|
| Independent review packet A | All 55 original prompts, 62 annotated objectives, 60 generated template descriptions, 55 expandable panels and 65 keyed blank rows including three scope exclusions |
| Evidence packet B | All 55 questions, baseline rankings, 74 calls, 55 final unions, 274 distinct linked sections and 55 keyed blank rows |
| Navigation and masking | Static offline documents, all internal anchors resolved. A omits retrieved chunk IDs and suggested assignments. It reveals plan roles and labels. B discloses benchmark rationale and alignment disagreements and must be withheld until A is locked. |
| Reproduction | Eight Phase 17C files regenerated in memory and matched byte for byte. All 140 baseline files and [30 prior phase artifacts](prior.sha256) matched SHA-256. |
| Import safety | Blank templates, wrong headers and incomplete input rejected. Local link checks reject duplicates, invalid IDs, scope misuse and invalid relations. |
| Calibration control | The Phase 16 machine mapping replayed through the separate scoring function. It reproduced 39/62 assignments, 43.01% step recall, 8.66% precision, 26/55 conditioned and 26/49 comparable decisions, with zero paired changes. No expert mapping was used. |

Packet checks were programmatic. They verify content and navigation structure, not device-specific rendering or human usability. B is a large self-contained HTML file and its section library uses serialized metadata. Use a desktop browser with local file access, expand A only after recording initial issues, and pilot the workflow before formal intake. Provide the Stage B vocabulary supplement in the coordinator instructions because the original blank form does not enforce categories. Keep reviewer sheets outside the repository. No packages were distributed.

## Verification record

| Suite | Passed |
|---|---:|
| Original repository | 103 |
| Phase 17B | 8 |
| Phase 17C | 8 |
| Phase 17D | 13 |
| Total | **132** |

[Prior suite log](regression.log) · [New suite and reproduction log](verification.log) · [Test code](test_review.py)

The new tests use blank forms, mathematical vectors, structural constraints and the original machine assignment. No reviewer responses were manufactured. Schema structure, rejection paths, hash controls, agreement arithmetic and the baseline calculation were exercised. No completed human submission was available to test a successful end-to-end release. No actual kappa, link agreement, adjudicated accuracy or independent legal quality score exists.

From the project root, run the following checks in the repaired environment.

```powershell
$env:HF_HUB_OFFLINE = '1'
$env:TRANSFORMERS_OFFLINE = '1'
$py = '.\.venv\Scripts\python.exe'
foreach ($suite in @('tests','reports/phase17b','reports/phase17c','reports/phase17d')) {
    & $py -B -m unittest discover -s $suite -v
    if ($LASTEXITCODE) { throw "Failed suite $suite" }
}
& $py -B reports/phase17c/evaluate.py
```

## Next milestone

Obtain independent Stage A submissions, measure pre-adjudication agreement and verify the release process on the first real intake. Resolve contested cases, archive a signed A digest and open B only afterward. Assess metadata and evidence disputes without revising A. Keep the first rescoring private until the reviews close. Approve and seal a separate confirmation protocol before any architectural comparison. The system remains at its frozen Phase 16 behavior.
