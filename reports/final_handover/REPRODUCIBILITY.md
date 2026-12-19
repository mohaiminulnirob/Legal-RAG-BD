# Offline audit and release custody

Use PowerShell from the project root. No inference, retrieval, data reconstruction or reviewer import is needed. Keep credentials, raw submissions, diagnostic drafts and masks private. The [release boundaries](../phase20e/RELEASE.md) apply.

## Snapshot map

* [Source inventory](tables/sources.csv) indexes 106 phase documents, selected configurations, result files, manifests and benchmark artifacts with SHA-256. [History](history/) preserves the three root documents byte-for-byte at the 19C.2 checkpoint. Links inside those copies assume their original root location.
* [17A](../phase17a/REPORT.md) records the Windows repair, 105 dependency pins and earlier commit. The re-bound interpreter was CPython 3.13.5. This was no fresh-install test. Retain original BM25 and Chroma snapshots, local BGE and reranker caches, package hashes, OS and CPU details. Historical fingerprints are incomplete.
* [Control](../phase20e/systems.json), [19C.1 lock](../phase19c/prospective.json), [19C.2 lock](../phase19c2/prospective.json) and phase plans define different scopes. Preserve original bytes and Windows path conventions. The [operational record](../phase19c2/REPRODUCE.md) explains error-body capture and reservations. Reservations are estimates.
* [Reasoning](tables/reasoning.csv) copies the [20E table](../phase20e/tables/performance.csv) excluding only superseded arms ending in _bounded. Use 18d/corrected arms ending in _adaptive. Reasoning rates use percentages. [Budgets](tables/budgets.csv) use proportions and eligible-query means. [Contrasts](tables/contrasts.csv) are fractional differences. [Matrices](tables/matrices.csv) are counts. [Retrieval](tables/retrieval.csv) uses fractions.
* [Comparison](tables/comparison.csv) and [cost](tables/cost.csv) cover matched cohorts. The all group means six questions. Use [19B snapshot](../phase19b/snapshot/ledger.csv) for its D55 totals. Figures are copies from [20E](../phase20e/INDEX.md) and [19C.2](../phase19c2/COMPARISON.md). [System comparison](figures/comparison.svg) supplements the seven diagrams.

## Integrity check

The original 19C.2 verifier passed before the three root updates. Running it directly now will flag the updated root documents. The following archive-aware check resolves only historical top-level documents to their respective history directories. Other paths remain relative to the project root. The [handover manifest](handover.sha256) covers the package and current root documents except the manifest itself. Keep a separately signed copy for provenance.

```powershell
$py = '.\.venv\Scripts\python.exe'
$env:HF_HUB_OFFLINE = '1'
$env:TRANSFORMERS_OFFLINE = '1'
@'
from pathlib import Path
import csv,hashlib,sys,runpy,re,xml.etree.ElementTree as ET
d=Path('reports/final_handover')
sys.path.insert(0,'reports/phase19c2')
v=runpy.run_path('reports/phase19c2/verify.py')
v['verify_prior']()
v['manifest'](Path('reports/hosted19c/integrity.sha256'),Path('reports/phase19c2/history'))
v['manifest'](Path('reports/phase19c2/integrity.sha256'),d/'history')
def check(path,expected):
    if hashlib.sha256(path.read_bytes()).hexdigest()!=expected:raise ValueError(path)
with (d/'tables/sources.csv').open(encoding='utf8') as f:
    for r in csv.DictReader(f):check(Path(r['path']),r['sha256'])
for f in d.glob('*.md'):
    t=f.read_text(encoding='utf8')
    t_links=re.sub(chr(96)*3+'.*?'+chr(96)*3,'',t,flags=re.S)
    for target in re.findall(r'\]\(([^)]+)\)',t_links):
        if not (d/target).exists():raise ValueError((f,target))
    if t.count(chr(96)*3)%2 or chr(64)*2 in t_links:raise ValueError(f)
for f in (d/'figures').glob('*.svg'):ET.parse(f)
for line in (d/'handover.sha256').read_text().splitlines():
    h,p=line.split('  ',1)
    check(Path(p),h)
print('Handover files, sources and document links verified')
'@ | & $py -B -X utf8 -
if ($LASTEXITCODE) { throw 'Audit failed' }
```

## Regression evidence

The recorded [201 cumulative checks](../phase19c2/regression/20e.log), [16 historical generation tests](../phase19c2/regression/original_fixture.log), [three coordinator tests](../phase19c2/regression/resume19c.log) and [11 control tests](../phase19c2/regression/phase19c2.log) total 231. This handover checked the archives without rerunning suites. Historical test_gates assumes an empty pilot cache. The recorded direct run failed on the populated cache. An initial isolated attempt lacked historical markers. The complete original fixture passed. Never erase receipts to recreate that state.

For independent regression checking in a working copy with an unused output directory, the existing offline commands are

```powershell
& $py -B -X utf8 -m pip check
& $py -B -X utf8 reports/phase20d/regress.py .tmp_test/independent_handover_check 20e
& $py -B -X utf8 reports/phase19c2/regression.py
```

Stop on nonzero status. Do not overwrite archives, rebuild manifests to accept drift, invoke live generation or point development software at sealed data.
