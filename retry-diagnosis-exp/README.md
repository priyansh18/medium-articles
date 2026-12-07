# Retry Diagnosis Experiment

A follow-up to [`retry-made-it-worse`](../retry-made-it-worse) (this repo's own earlier
retry-strategy experiment, published as "I Showed My Coding Agent Its Own Bug. It Copied the
Bug Twice."). That piece compared blind resend vs error-aware retry. This one adds a third
condition that piece did not test: a second model call that diagnoses the root cause first,
then hands that diagnosis to the retry instead of the raw error.

**Result: on 5 genuine baseline failures (out of 257 cold-start attempts, 14-task bank, local
llama3.1:8b), blind resend fixed 4/5, error-aware retry fixed 5/5 (both consistent with the
earlier piece on a different task bank), and diagnosis-guided retry fixed only 3/5 -- one of the
two unfixed cases came out worse than the baseline it started from, because the diagnosis
confidently named the wrong root cause and the retry trusted it.**

Full writeup: [I Added a Second AI Call to Diagnose the Bug First. It Made Things
Worse.](https://medium.com/@singhalpriyansh58/) (link added on publish).

## Files

- `tasks.py` -- the 14 seeded-bug Python tasks (shared bank, also used in two earlier articles
  in this series), each with a pytest suite.
- `run_experiment.py` -- the experiment: cold-start baseline (model writes the function from
  scratch, never shown existing code), then on every genuine failure, three retry conditions
  (`same`, `error`, `verifier`), repeated across up to 20 full passes through the task bank
  until 10 cumulative failures accumulate or the repeat cap is hit (the run behind these
  results hit the cap at 19 repeats with 5 cumulative failures, a real, non-cherry-picked
  stopping point, not a forced round number).
- `raw_results.jsonl` -- full raw output, 277 logged trials, one row per attempt.
- `run_log.txt` -- the run's own console log.
- `gen_chart.py` -- builds the article's results chart (`retry-conditions-fixed-rate.png`), PIL
  only, no matplotlib dependency.

## Reproduce it

```
python3 run_experiment.py   # needs a local Ollama server with llama3.1:8b pulled
python3 gen_chart.py
```

## License

MIT. See `LICENSE`.
