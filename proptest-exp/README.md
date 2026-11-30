# Can AI-Generated Tests Actually Catch Bugs?

A small, local, $0, fully reproducible test of whether switching an AI agent's test-generation
instruction from ordinary example-based unit tests to Hypothesis property-based tests changes how
many of a known set of seeded bugs it actually catches.

**Result: across 4 complete repeats, unit tests caught more seeded bugs on average than property
tests did (28.6% vs 19.6%), but the gap traces mostly to validity, not test-design philosophy: only
21.4% of generated property-test suites even passed against the correct implementation (vs 30.4% for
unit tests), and the dominant reason, 34 of 44 invalid property trials, was a syntactically fine test
asserting a plain wrong general invariant, not a missing import or an API mistake.**
Full writeup: [link added on publish].

See `methodology.md` for the exact setup and `aggregate.py`'s output for the full numeric breakdown.

## Files

- `tasks.py` -- 14 small Python functions, each specified by a plain-English behavior description
  only, each with a correct reference implementation and a buggy one with exactly one seeded defect.
- `sanity_check.py` -- confirms all 14 seeded bugs are real (buggy and correct implementations
  disagree on at least one probe input) before any model call.
- `run_experiment.py` -- the original auto-provider run (confounded, excluded from the article's
  numbers, kept for transparency) plus the shared grading logic (`extract_code`, `run_pytest`,
  `build_prompt`) reused by every other script here.
- `run_controlled.py` -- forced-provider 2x2 design (gemini, ollama) x (unit, property); the gemini
  half mostly hit Gemini's free-tier daily quota (429 errors), excluded from the article.
- `run_ollama_more.py` -- finishes a partial repeat and adds one more full repeat, Ollama-only.
- `aggregate.py` -- reconstructs the 4 complete Ollama-only repeats from fixed row-index ranges
  (not every script tagged `repeat_tag`) and prints the per-repeat and mean catch/validity rates,
  plus a per-task breakdown. This is the script that produced every number in the article.
- `raw_results.jsonl` -- every raw trial from every run this experiment went through, including the
  confounded and quota-exhausted blocks, each the honest consequence of the next run's design fix.
- `repeat34_log.txt` -- stdout log of the final two repeats.
- `methodology.md` -- model, design, task set, and known limitations.
- `charts/gen_chart.py`, `charts/unit-vs-property-catch-rate.png` -- the article's results chart
  (PIL only, no matplotlib dependency) and the script that built it.
- `failure_examples/wrong_invariant_clamp.md` -- one annotated real completion: a Hypothesis test
  that runs cleanly but asserts an incorrect general rule about `clamp`.

## Reproduce it

```
ollama pull llama3.1:8b
python3 sanity_check.py
python3 run_controlled.py   # forced ollama half is free data; forced gemini half needs a key
python3 run_ollama_more.py  # two more full repeats, ollama-only
python3 aggregate.py
python3 charts/gen_chart.py
```

Not deterministic: `llama3.1:8b` runs at Ollama's default settings, no seed pinned. A fresh run will
not reproduce these exact numbers. This run's own 4 repeats already show real spread (unit catch rate
ranged 14.3% to 42.9%); it's expected to reproduce the general shape, not the precise percentages.

## License

MIT, see `LICENSE`.
