"""Retry-strategy experiment (EXPERIMENT_SERIES item 9): 14 bug-fix tasks (shared bank from
the instr-exp article), one baseline attempt each via local Ollama (llama3.1:8b, free,
unlimited), then for every baseline FAILURE, three retry conditions:

  same     -- resend the identical prompt (no new information), a fresh sample.
  error    -- append the real pytest failure output from the baseline attempt and ask to fix it.
  verifier -- a second LLM call reads the failing code + test output and writes a one-sentence
              root-cause diagnosis (not the fix); that diagnosis is appended to the retry prompt.

Every attempt (baseline and retry) is scored two ways: whole-file pass/fail (pytest exit code)
and a per-test pass COUNT parsed from pytest's own summary line, so a retry that still fails but
breaks MORE individual assertions than the baseline ("made it worse") is distinguishable from one
that fails the same way or partially improves. All results logged to raw_results.jsonl, one row
per attempt.
"""
import json
import os
import re
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(__file__)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "tools"))

from tasks import TASKS  # noqa: E402
from llm_fallback import generate_text  # noqa: E402

CODE_FENCE_RE = re.compile(r"```(?:python)?\n(.*?)```", re.DOTALL)
SUMMARY_RE = re.compile(r"(\d+) passed(?:, (\d+) failed)?|(\d+) failed")


def extract_code(raw):
    m = CODE_FENCE_RE.search(raw)
    if m:
        return m.group(1).strip()
    lines = raw.strip().splitlines()
    code_start = 0
    for i, line in enumerate(lines):
        if line.strip().startswith("def "):
            code_start = i
            break
    return "\n".join(lines[code_start:]).strip()


def run_pytest(code, test_code, timeout=20):
    with tempfile.TemporaryDirectory() as d:
        with open(os.path.join(d, "solution.py"), "w") as f:
            f.write(code)
        with open(os.path.join(d, "test_solution.py"), "w") as f:
            f.write(test_code)
        try:
            r = subprocess.run(
                [sys.executable, "-m", "pytest", "test_solution.py", "-q"],
                cwd=d, capture_output=True, text=True, timeout=timeout,
            )
            out = (r.stdout + r.stderr)[-2000:]
            return r.returncode == 0, out
        except subprocess.TimeoutExpired:
            return False, "TIMEOUT running pytest"


def parse_counts(pytest_out):
    """Return (n_passed, n_failed) parsed from pytest's own short summary line."""
    n_passed, n_failed = 0, 0
    m_pass = re.search(r"(\d+) passed", pytest_out)
    if m_pass:
        n_passed = int(m_pass.group(1))
    m_fail = re.search(r"(\d+) failed", pytest_out)
    if m_fail:
        n_failed = int(m_fail.group(1))
    return n_passed, n_failed


def build_baseline_prompt(task):
    return (
        f"Task: {task['description']}\n\n"
        "Write this function from scratch (you are not shown any existing implementation). "
        "Return ONLY the function, as a single Python code block. No other text."
    )


def build_error_retry_prompt(task, prior_code, pytest_out):
    return (
        f"Task: {task['description']}\n\n"
        f"You previously wrote this fix:\n\n```python\n{prior_code}```\n\n"
        f"It fails these tests:\n\n{pytest_out}\n\n"
        "Return ONLY a corrected function, as a single Python code block. No other text."
    )


def build_verifier_prompt(task, prior_code, pytest_out):
    return (
        f"Task: {task['description']}\n\n"
        f"A proposed fix:\n\n```python\n{prior_code}```\n\n"
        f"It fails these tests:\n\n{pytest_out}\n\n"
        "In ONE sentence, name the specific root cause of the bug in the proposed fix above "
        "(do not write corrected code, just the diagnosis)."
    )


def build_verifier_retry_prompt(task, prior_code, diagnosis):
    return (
        f"Task: {task['description']}\n\n"
        f"You previously wrote this fix:\n\n```python\n{prior_code}```\n\n"
        f"A reviewer diagnosed the bug as: {diagnosis}\n\n"
        "Return ONLY a corrected function, as a single Python code block. No other text."
    )


def attempt(task, prompt, out_f, condition, extra=None):
    trial = {"task_id": task["id"], "condition": condition, "forced_provider": "ollama"}
    if extra:
        trial.update(extra)
    try:
        raw, used = generate_text(prompt, provider="ollama")
        trial["provider"] = used
        trial["raw_response"] = raw
        code = extract_code(raw)
        trial["extracted_code"] = code
        if not code.strip().startswith("def "):
            trial["pass"] = False
            trial["parse_error"] = True
            trial["pytest_output"] = "extracted code did not start with 'def ' -- parse failure"
            trial["n_passed"], trial["n_failed"] = 0, 0
        else:
            passed, pytest_out = run_pytest(code, task["test_code"])
            trial["pass"] = passed
            trial["parse_error"] = False
            trial["pytest_output"] = pytest_out
            trial["n_passed"], trial["n_failed"] = parse_counts(pytest_out)
    except Exception as e:
        trial["pass"] = False
        trial["parse_error"] = True
        trial["error"] = str(e)
        trial["n_passed"], trial["n_failed"] = 0, 0
    out_f.write(json.dumps(trial) + "\n")
    out_f.flush()
    print(f"{condition:9s} {task['id']:25s} -> {'PASS' if trial.get('pass') else 'FAIL'} "
          f"(passed={trial.get('n_passed')} failed={trial.get('n_failed')})", flush=True)
    time.sleep(0.3)
    return trial


def run_retries(task, base, repeat_tag, out_f):
    prior_code = base.get("extracted_code", "")
    pytest_out = base.get("pytest_output", "")
    base_counts = (base.get("n_passed", 0), base.get("n_failed", 0))
    extra0 = {"baseline_n_passed": base_counts[0], "baseline_n_failed": base_counts[1], "repeat_tag": repeat_tag}

    attempt(task, build_baseline_prompt(task), out_f, "same", extra=dict(extra0))
    attempt(task, build_error_retry_prompt(task, prior_code, pytest_out), out_f, "error", extra=dict(extra0))
    diag_trial = attempt(task, build_verifier_prompt(task, prior_code, pytest_out), out_f, "verifier_diagnosis",
                          extra={"repeat_tag": repeat_tag})
    diagnosis = diag_trial.get("raw_response", "").strip()
    extra0["diagnosis"] = diagnosis
    attempt(task, build_verifier_retry_prompt(task, prior_code, diagnosis), out_f, "verifier", extra=extra0)


def main():
    out_path = os.path.join(HERE, "raw_results.jsonl")
    out_f = open(out_path, "w")

    target_failures = 10
    max_repeats = 20
    total_failures = 0
    repeat = 0

    while total_failures < target_failures and repeat < max_repeats:
        repeat += 1
        tag = f"repeat{repeat}"
        for task in TASKS:
            base = attempt(task, build_baseline_prompt(task), out_f, "baseline", extra={"repeat_tag": tag})
            if not base["pass"]:
                total_failures += 1
                run_retries(task, base, tag, out_f)
        print(f"\n--- after {tag}: {total_failures} cumulative failures ---\n")

    out_f.close()
    print(f"\nDone after {repeat} repeat(s), {total_failures} baseline failures retried. Raw results:", out_path)


if __name__ == "__main__":
    main()
