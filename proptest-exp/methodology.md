# Methodology: do AI-generated property-based tests catch more seeded bugs than AI-generated example-based unit tests?

**Model:** `llama3.1:8b`, running locally via Ollama, accessed through a local `generate_text(prompt,
provider="ollama")` fallback wrapper. $0 cost, fully local, no API calls for the data reported in the
article. Gemini's free tier was tried first for a fully-controlled 2x2 provider x condition design, but
hit its daily per-account quota (20 requests/day) partway through, returning HTTP 429
`RESOURCE_EXHAUSTED` for nearly the entire forced-Gemini block. That block is excluded from every
number reported in the article; it is kept in the raw data file for transparency, tagged
`forced_provider: "gemini"`.

**Design: one shared task set, two test-generation conditions, repeated trials.** 14 small,
self-contained Python functions (`tasks.py`), each specified by a plain-English behavior description
only (the model never sees the correct or buggy implementation's code). Each function has a CORRECT
reference implementation and a BUGGY implementation with exactly one seeded defect. `sanity_check.py`
confirms all 14 bugs are real before any model call: every buggy implementation disagrees with the
correct one on at least one probe input.

Each task is sent to the model under two conditions:

- **unit:** write ordinary example-based pytest tests, fixed concrete inputs and expected outputs,
  no property-based testing library.
- **property:** write pytest tests using Hypothesis (`@given(...)`), expressing correctness as general
  invariants over randomly generated inputs rather than fixed examples.

**Grading (`run_experiment.py`):** the model's raw response is parsed for a fenced Python code block
(falling back to raw text if none found), and the extracted test file is run in an isolated subprocess
against the task's real `correct_code` first (a test suite that fails against the correct
implementation is invalid and discarded), then against the `buggy_code`. A trial counts as
`caught_bug` only if the test suite is valid against the correct implementation AND fails against the
buggy one. No LLM self-grading, no reading responses by eye. Everything is scored by actual pytest
exit codes.

**Multiple independent repeats, not one pass:** because a single local 8B model run showed real
run-to-run instability during this experiment, the reported numbers are an average across every
complete Ollama-only repeat actually run this session, with the per-repeat spread shown rather than
hidden behind a single mean. The confounded first run (`provider="auto"`, no explicit provider forced,
mixing Gemini and Ollama within the same condition due to rate-limit fallover) is excluded from every
headline number for the same reason the Gemini block is: it cannot isolate the test-style effect from
the provider effect.

**What this is not:** a benchmark of Hypothesis, of property-based testing in general, or of any model
other than a free, local 8B model. It is one small model, one set of 14 tasks, repeated Ollama-only
trials, scored by a deterministic subprocess grade. The honest scope is: on this run, with this model,
this is what switching the test-generation instruction from example-based to property-based did to the
seeded-bug catch rate on these 14 tasks, across the repeats actually completed, including the
run-to-run spread, nothing stronger.

**No cherry-picking:** the result reported in the article is whatever the complete set of repeats
actually shows, including if the pattern is flat, noisy, or counter to the original hypothesis that
property tests would catch more bugs.
