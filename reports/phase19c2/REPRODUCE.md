# Reproduction and custody

Use the project's Python virtual environment and original file bytes. All commands below are offline and run from the repository root in PowerShell. The schedule includes Windows relative paths. Preserve line endings. The prospective checksum includes the design, checker, scheduler, comparison inputs and historical validators. The final integrity manifest also covers post-freeze analysis and operational scripts.

```powershell
$py = '.\.venv\Scripts\python.exe'
$d = 'reports/phase19c2'
& $py -B -X utf8 "$d/study.py" verify
& $py -B -X utf8 "$d/replay.py"
& $py -B -X utf8 "$d/compare.py" snapshot
& $py -B -X utf8 "$d/accounting.py" save
& $py -B -X utf8 "$d/figure.py"
& $py -B -X utf8 reports/hosted19c/packet_map.py "$d/pilot_snapshot"
& $py -B -X utf8 "$d/verify.py"
& $py -B -X utf8 "$d/regression.py"
& $py -B -X utf8 reports/phase20d/regress.py .tmp_test/independent_19c2_check 20e
```

The last command requires an unused destination. Comparison writers compare existing bytes before any write. Reproducing randomized review order requires the saved mask. Verification checks both masks, source slices, content, blank forms and coverage. The previous hosted checksum list resolves its three top-level documents to byte copies in history. Earlier baselines use their own archived copies.

## Execution history

The frozen study.py pilot command used --confirmed-free 75000 on the confirmed Free organization. A 400 stopped the runner. After that permanent response, continue_pilot.py with --confirmed-free continued the bounded diagnostic schedule through request exhaustion using the same frozen task objects and existing receipt keys. This operational change allowed collection of per-request 400 bodies and continuation past permanent 400 errors only. Neither schemas, parameters, ordering of unique payloads nor the gate changed. No repair, credit for diagnostic text, alternative model, credential rotation or HTTP retry. Never reissue the pilot or run full. The gate is closed.

The first continuation (archived as initial_resume.py) paused after nine attempts. It reserved 10,000 tokens for each unmetered 400. The next continuation used accounting.py for a tighter operational estimate within the same 75,000-token envelope. For a 400 with quota headers reserve the full minute allowance minus remaining, plus refill during request time with one additional second, plus the full 2,048 completion cap. Retain 10,000 for the first response without headers. These reservations may double count output and are neither metered consumption nor proof of a daily balance. No error receipt is resubmitted.

The 201 earlier tests run through phase20d/regress.py. A direct 19C test run against the populated historical pilot cache failed test_gates because run returns before the budget check when nothing remains to send. The isolated harness restores its initial pre-pilot cache state with byte copies of unchanged test and input files, including 19B receipts. An initial fixture omitted 19B markers and failed the orphan check. Both diagnostic logs are retained. The complete fixture passes all 16. Three coordinator and eleven new control tests run separately. This is a fixture dependency, not a fix to historical code.

## Coordinator

Follow [review permissions and staging](../resume19c/COORDINATOR.md) and [the original rubric](../phase19a/RUBRIC.md). Release only the designated A or B directory under pilot_snapshot/private to the corresponding authorized independent reviewer. Never share PRIVATE.json, receipts, technical status or crosswalks with them. Each form is blank. Use only actual cited spans in the index. A primary or secondary token identifies one exact excerpt. NONE means no selection. Raw JSON may be rejected diagnostic text. Rate what is present without completing it. Record possible unmasking due to repeated text, empty source sets or response style. Local terminal messages and rejected drafts are not deployable answers. No scoring of absent output. Keep versions separate.

After genuine independent submissions, preserve originals and measure agreement before adjudication.

```powershell
& $py -B reports/phase19a/ratings.py "$d/pilot_snapshot/private" "$env:REVIEW_DIR/left.csv" "$env:REVIEW_DIR/right.csv" "$env:REVIEW_DIR/agreement19c2.json"
```

No receipt of reviews or benchmark access is implied.
