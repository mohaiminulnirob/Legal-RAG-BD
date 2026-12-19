"""Read-only arithmetic and integrity audit. Run with Python 3.13, assertions enabled."""
import hashlib
import json
import math
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

if not __debug__:
    raise RuntimeError("Run without -O")
here = Path(__file__).resolve().parent
root = here.parents[1]
manifest = (here / "baseline.sha256").read_text().splitlines()
for line in manifest:
    digest, name = line.split("  ", 1)
    with (root / name).open("rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == digest, name
print("Hashes verified", len(manifest))
base = root / "data/benchmark"
raw = (base / "reasoning_queries.json").read_bytes()
bench = json.loads(raw)
doc = json.loads((base / "reasoning/results/phase16_comparison_corrected.json").read_bytes())
assert doc["benchmark_sha256"] == hashlib.sha256(raw).hexdigest()
assert doc["dataset_version"] == bench["dataset_version"] == "1.0.1-pilot"
assert doc["run_status"] == "complete" and doc["comparison_version"] == "1.1"
assert doc["retrieval_settings"] == {"top_k": 5, "candidate_k": 20}
rows = doc["per_query"]
assert len(rows) == len({r["query_id"] for r in rows}) == doc["query_count"] == 55
assert doc["progress"] == dict(completed_queries=55, total_queries=55)
assert Counter(r["category"] for r in rows) == doc["category_counts"]
metrics = doc["metrics"]
B, A = "phase8_baseline", "phase14_adaptive"
samples = defaultdict(list)
costs = defaultdict(list)
outcomes = []
changes = Counter()
matches = Counter()
call_settings = Counter()

def score(name, gold, ids, saved, initial=False):
    found = set(list(dict.fromkeys(ids))[:5] if initial else ids)
    hits = len(found & gold)
    suffix = "@5" if initial else ""
    values = {"recall"+suffix: hits / len(gold) if gold else 0,
              "precision"+suffix: hits / (5 if initial else len(found) or 1),
              "hit"+suffix: int(bool(hits))}
    assert saved == dict(values, gold_evidence_count=len(gold),
                         retrieved_unique_count=len(set(ids))), (qid, name)
    if gold:
        samples[name].append(values)
    return hits

for item, r in zip(bench["items"], rows, strict=True):
    qid = item["query_id"]
    for key in ("query_id", "category", "expected_outcome", "fact_detection_status", "required_user_facts"):
        assert item[key] == r[key], (qid, key)
    calls = r["retrieval_cost"][A]["calls"]
    call_settings.update((c["top_k"], c["candidate_k"], bool(c["step_id"])) for c in calls)
    first = calls[0]["chunk_ids"] if calls else []
    assert first == r["adaptive_initial_evidence_ids"]
    for system, batches in [(B, [r["baseline_evidence_ids"]]), (A, [c["chunk_ids"] for c in calls])]:
        ids = [x for batch in batches for x in batch]
        counts = len(batches), len(ids), len(set(ids))
        assert counts == tuple(r["retrieval_cost"][system][k] for k in
                               ("call_count", "total_records_returned", "unique_records_returned"))
        costs[system].append(counts)
    plan = defaultdict(list)
    for step in r["planned_steps"]:
        plan[step["issue_type"]].append(step["step_id"])
    trace = {s["benchmark_step_id"]: s for s in r["per_step_evidence"]}
    assert len(trace) == len(item["expected_reasoning_steps"]) == len(r["per_step_evidence"])
    gold = set()
    missing = False
    for expected in item["expected_reasoning_steps"]:
        s = trace[expected["step_id"]]
        issue = expected["issue_type"]
        sid = plan[issue].pop(0) if plan[issue] else None
        assert s["issue_type"] == issue and s["system_step_id"] == sid
        assert s["match_status"] == ("matched" if sid else "no_matching_system_step")
        matches[s["match_status"]] += 1
        g = {x["chunk_id"] for x in expected["relevant_evidence"]}
        gold.update(g)
        assert g == set(s["gold_evidence_ids"])
        initial = next((c["chunk_ids"] for c in calls if sid and c["step_id"] == sid), [])
        assert initial == s["initial_retrieval_ids"]
        score("per_step_initial_retrieval", g, initial, s["initial_retrieval"], True)
        final = s["final_retrieved_ids"]
        assert (sid or not final) and set(final) <= set(r["adaptive_final_evidence_ids"])
        hit = score("per_step_final_coverage", g, final, s["final_coverage"])
        assert bool(hit) == s["gold_hit_final"]
        if g and not hit:
            missing = True
    assert gold == set(r["gold_evidence_ids"])
    for system, ids in [(B, r["baseline_evidence_ids"]), (A, first)]:
        score(system, gold, ids, r["initial_retrieval"][system], True)
    any_hit = score("final_evidence_coverage", gold, r["adaptive_final_evidence_ids"], r["final_evidence_coverage"])
    label = item["expected_outcome"]
    target = "uncertainty" if label == "answer" and missing else label
    pred = {"no_reasoning_steps":"out_of_scope", "uncertainty_acknowledged":"uncertainty",
            "awaiting_clarification":"clarify", "stopped":"stop",
            "completed":"clarify" if "clarify" in r["selected_actions"] else "answer"}[r["reasoning_state"]]
    external = label == "clarify" and item["fact_detection_status"] == "requires_external_annotation"
    assert not r["clarification_facts_supplied"] and external == r["clarification_expected_but_unobservable"]
    assert pred == r["adaptive_outcome"] and target == r["expected_outcome_given_retrieved_evidence"]
    assert (label == pred) == r["adaptive_outcome_matches_annotation"]
    assert (target == pred) == r["adaptive_outcome_correct"]
    stage = None
    if target != pred:
        if label != "out_of_scope" and not r["planned_steps"]:
            stage = "classification_or_planning"
        elif external:
            stage = "missing_fact_information_not_supplied"
        elif pred == "uncertainty":
            stage = "sufficiency_or_next_action_policy"
        else:
            stage = "planning_or_next_action_policy"
    assert stage == r["failure_stage"]
    outcomes.append((label, target, pred, external))
    if label != target:
        changes[bool(any_hit), pred] += 1

for name, data in samples.items():
    saved = metrics["initial_retrieval"][name] if name in (A, B) else metrics[name]
    assert len(data) == saved["evidence_evaluable_count"]
    for key in data[0]:
        dest = key.replace("hit", "hit_rate") if key.startswith("hit") else "mean_"+key
        assert math.isclose(saved[dest], mean(v[key] for v in data), rel_tol=1e-12)
for system, key in [(A, "adaptive_retrieval_cost"), (B, "phase8_retrieval_cost")]:
    calls, records, unique = map(sum, zip(*costs[system]))
    assert metrics[key] == dict(total_calls=calls, mean_calls_per_query=calls/len(rows),
        total_records_returned=records, total_unique_records_returned=unique,
        mean_unique_records_per_query=unique/len(rows))
for index, suffix in [(0, "_vs_annotations"), (1, ""), (1, "_information_comparable")]:
    subset = [o for o in outcomes if not (suffix == "_information_comparable" and o[3])]
    correct = sum(o[index] == o[2] for o in subset)
    assert metrics["adaptive_outcome_accuracy"+suffix] == correct/len(subset)
    if subset == outcomes:
        matrix = defaultdict(Counter)
        for o in subset:
            matrix[o[index]][o[2]] += 1
        assert matrix == metrics["adaptive_outcome_confusion"+suffix]
    print("adaptive_outcome_accuracy"+suffix, correct, "/", len(subset))
assert metrics["clarification_gold_facts_not_supplied_cases"] == sum(o[3] for o in outcomes)
for field, groups in doc["failure_analysis"].items():
    expected = defaultdict(list)
    for r in rows:
        expected[r[field] or "no_failure"].append(r["query_id"])
    assert groups == [dict(label=k, count=len(v), query_ids=v) for k,v in sorted(expected.items())]
print(matches, changes, call_settings)
print("Phase 16 audit passed")
