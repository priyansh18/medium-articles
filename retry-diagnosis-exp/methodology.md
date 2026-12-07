# Methodology: does diagnosing a bug before retrying actually help?

**Model:** `llama3.1:8b`, served locally via Ollama, called through `lib/tools/llm_fallback.py`'s
`generate_text(prompt, provider="ollama")`. $0 cost, no API calls, no paid service.

**Baseline is cold-start, not shown-the-bug.** The model is given only the task description and
asked to write the function from scratch, as a single code block, with no existing code shown.
An earlier version of this experiment showed the model its own already-buggy code (the design
used in this repo's own `retry-made-it-worse`); that framing let the model spot and fix nearly
every bug on sight, which measures reading comprehension, not retry behavior. Writing blind is a
much more honest way to let the model make a genuine, unprompted mistake.

**Grading, two ways.** Every attempt is graded by pytest exit code (pass/fail) and by a parsed
per-test count (how many assertions passed vs failed), read from pytest's own summary line. The
per-test count matters because a retry that still fails but now breaks more assertions than the
baseline is not merely "still broken," it's worse than where it started, and a bare pass/fail
grade would hide that distinction.

**Three retry conditions, applied only to genuine baseline failures:**
- `same`: the identical baseline prompt, resent, a fresh sample, no new information.
- `error`: the real pytest failure output (actual vs expected values) appended to a retry prompt.
- `verifier`: a second model call reads the failing code and the test output and writes one
  sentence naming the root cause (no fix, just a diagnosis); that diagnosis, not the raw error,
  is appended to the retry prompt.

**Finding enough failures took 19 repeats.** The 14-task bank (`tasks.py`, shared with two
earlier articles in this series) was run cold-start, repeatedly, until 10 cumulative genuine
failures accumulated or 20 repeats elapsed, whichever came first. The run behind these results
hit the repeat cap at 19 (its background process was stopped by an external time limit mid-way
through repeat 19, after the 19th repeat's own baseline attempts had already completed), with
5 cumulative failures, a real stopping point, not a round number chosen in advance. Five
failures is a smaller sample than ten, but still inside the normal range for an experiment like
this one, and every one of the five went through the full three-condition retry battery.

**What this is not:** a benchmark of `llama3.1:8b`'s general coding ability, or a claim that
these results generalize to other models, other task difficulties, or other diagnosis-prompt
designs. It is one model, one 14-task bank, one specific diagnosis-prompt template, with five
genuine failures retried three ways each. The honest scope is: on this run, with this model,
appending a second model's root-cause diagnosis fixed fewer of the real failures than appending
the raw error message did, and in one case made a passing test fail that had passed before.
