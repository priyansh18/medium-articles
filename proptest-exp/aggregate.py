"""Aggregate raw_results.jsonl into honest per-repeat and mean stats.

The file has mixed provenance across several script runs this week, not all of
which stamped a "repeat_tag" field, so repeat boundaries have to be
reconstructed from fixed row-index ranges (verified by forced_provider/count
at each boundary) rather than trusted purely from the field:

  rows[0:28]    original confounded auto-provider run (provider="auto",
                mixed Ollama/Gemini within a condition) -- EXCLUDED, cannot
                isolate the test-style effect from the provider effect.
  rows[28:56]   run_controlled.py's forced-gemini block -- EXCLUDED, nearly
                all 429 RESOURCE_EXHAUSTED (free-tier daily quota hit), not
                real data.
  rows[56:84]   run_controlled.py's forced-ollama block = repeat 1 (complete,
                14 unit + 14 property), no repeat_tag field.
  rows[84:112]  run_ollama_repeat.py's run = repeat 2 (complete, 14+14), no
                repeat_tag field.
  rows[112:116] pre-existing partial repeat-3 fragment (4 unit-only rows for
                the 4 tasks run_ollama_more.py's skip_unit_ids deliberately
                did NOT regenerate), no repeat_tag field.
  rows[116:140] run_ollama_more.py's repeat3 continuation, repeat_tag="repeat3"
                (10 remaining unit rows + 14 property rows). Combined with the
                4-row fragment above, this is the complete repeat 3 (14+14).
  rows[140:168] run_ollama_more.py's repeat4, repeat_tag="repeat4" (complete,
                14+14).
"""
import json
import os
import statistics

HERE = os.path.dirname(__file__)
PATH = os.path.join(HERE, "raw_results.jsonl")

rows = []
with open(PATH) as f:
    for line in f:
        rows.append(json.loads(line))

print(f"Total rows in file: {len(rows)}")

repeats = {
    "repeat1": rows[56:84],
    "repeat2": rows[84:112],
    "repeat3": rows[112:116] + rows[116:140],
    "repeat4": rows[140:168],
}

per_repeat_catch = {"unit": [], "property": []}
per_repeat_valid = {"unit": [], "property": []}

for tag, subset in repeats.items():
    assert all(r.get("forced_provider") == "ollama" for r in subset), f"{tag} has a non-ollama row"
    n_unit = sum(1 for r in subset if r["condition"] == "unit")
    n_prop = sum(1 for r in subset if r["condition"] == "property")
    print(f"=== {tag} (n={len(subset)}, unit={n_unit}, property={n_prop}) ===")
    for cond in ("unit", "property"):
        c = [r for r in subset if r["condition"] == cond]
        n_valid = sum(1 for r in c if r.get("valid_against_correct"))
        n_caught = sum(1 for r in c if r.get("caught_bug"))
        print(f"  {cond:9s}: valid {n_valid}/{len(c)}  caught(validity-adjusted) {n_caught}/{len(c)}")
        per_repeat_valid[cond].append(n_valid / len(c))
        per_repeat_catch[cond].append(n_caught / len(c))
    print()

print("=== Mean catch rate across the 4 complete repeats (repeat-to-repeat spread shown) ===")
for cond in ("unit", "property"):
    rates = per_repeat_catch[cond]
    mean = statistics.mean(rates)
    print(f"  {cond:9s}: mean {mean:.2%}  per-repeat: {[f'{r:.0%}' for r in rates]}  "
          f"range {min(rates):.0%}-{max(rates):.0%}")

print("\n=== Mean validity rate (is the generated test suite even correct against the real impl) ===")
for cond in ("unit", "property"):
    rates = per_repeat_valid[cond]
    mean = statistics.mean(rates)
    print(f"  {cond:9s}: mean {mean:.2%}  per-repeat: {[f'{r:.0%}' for r in rates]}  "
          f"range {min(rates):.0%}-{max(rates):.0%}")

print("\n=== Per-task catch count out of 4 repeats (unit condition) ===")
from tasks import TASKS  # noqa: E402
for cond in ("unit", "property"):
    print(f"-- {cond} --")
    for t in TASKS:
        caught_count = sum(
            1 for tag, subset in repeats.items()
            for r in subset if r["task_id"] == t["id"] and r["condition"] == cond and r.get("caught_bug")
        )
        print(f"  {t['id']:30s} {caught_count}/4")
