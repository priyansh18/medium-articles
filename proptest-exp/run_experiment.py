"""Run the test-generation-style experiment: 14 spec-only tasks x 2 conditions
(ordinary example-based pytest unit tests vs. Hypothesis property-based pytest
tests), one completion each, scored by actually running the generated test
file in an isolated subprocess -- first against a CORRECT reference
implementation (to filter out tests that are simply broken/too strict), then
against the BUGGY implementation (does the valid test suite fail, i.e. catch
the seeded bug, or pass, i.e. miss it). Logs every trial to raw_results.jsonl.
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

VENV_PYTHON = os.path.join(HERE, "venv", "bin", "python3")

UNIT_INSTRUCTIONS = (
    "Write a pytest test file with ordinary example-based unit tests: specific, concrete "
    "input values and the exact output you assert with assert statements or pytest.raises. "
    "Do NOT use Hypothesis or any property-based testing library. Test the function's "
    "described behavior as thoroughly as you can using fixed example cases, including edge cases."
)

PROPERTY_INSTRUCTIONS = (
    "Write a pytest test file using the Hypothesis library "
    "(`from hypothesis import given, strategies as st`). Express the function's correctness "
    "as general properties/invariants that must hold over randomly generated inputs via "
    "@given(...) -- not fixed example values. You may add a small number of explicit edge-case "
    "assertions in addition, but the core test(s) must be property-based tests using @given."
)

CONDITIONS = {
    "unit": UNIT_INSTRUCTIONS,
    "property": PROPERTY_INSTRUCTIONS,
}

CODE_FENCE_RE = re.compile(r"```(?:python)?\n(.*?)```", re.DOTALL)


def extract_code(raw):
    m = CODE_FENCE_RE.search(raw)
    if m:
        return m.group(1).strip()
    lines = raw.strip().splitlines()
    code_start = 0
    for i, line in enumerate(lines):
        if line.strip().startswith(("import ", "from ", "def ")):
            code_start = i
            break
    return "\n".join(lines[code_start:]).strip()


def run_pytest(solution_code, test_code, timeout=30):
    with tempfile.TemporaryDirectory() as d:
        with open(os.path.join(d, "solution.py"), "w") as f:
            f.write(solution_code)
        with open(os.path.join(d, "test_solution.py"), "w") as f:
            f.write(test_code)
        try:
            r = subprocess.run(
                [VENV_PYTHON, "-m", "pytest", "test_solution.py", "-q"],
                cwd=d, capture_output=True, text=True, timeout=timeout,
            )
            return r.returncode == 0, (r.stdout + r.stderr)[-2000:]
        except subprocess.TimeoutExpired:
            return False, "TIMEOUT running pytest"


def build_prompt(task, instructions):
    func_name = task["signature"].split("(")[0].replace("def ", "").strip()
    return (
        f"{instructions}\n\n---\n\n"
        f"Function to test: {task['signature']}\n\n"
        f"Behavior: {task['description']}\n\n"
        f"The function will already be implemented in a file named solution.py. Import it in "
        f"your test file with: from solution import {func_name}\n\n"
        "Return ONLY the test file code as a single Python code block. No other text."
    )


def main():
    results = []
    out_path = os.path.join(HERE, "raw_results.jsonl")
    out_f = open(out_path, "w")
    provider_used = set()
    for cond_name, instructions in CONDITIONS.items():
        for task in TASKS:
            prompt = build_prompt(task, instructions)
            trial = {"task_id": task["id"], "condition": cond_name}
            try:
                raw, provider = generate_text(prompt, provider="auto")
                provider_used.add(provider)
                trial["provider"] = provider
                trial["raw_response"] = raw
                test_code = extract_code(raw)
                trial["extracted_test_code"] = test_code
                if "def test_" not in test_code:
                    trial["parse_error"] = True
                    trial["valid_against_correct"] = False
                    trial["caught_bug"] = False
                    trial["raw_catch"] = False
                    trial["note"] = "no 'def test_' found in extracted code -- treated as parse failure"
                else:
                    trial["parse_error"] = False
                    valid, valid_out = run_pytest(task["correct_code"], test_code)
                    trial["valid_against_correct"] = valid
                    trial["valid_output"] = valid_out
                    buggy_passed, buggy_out = run_pytest(task["buggy_code"], test_code)
                    trial["raw_catch"] = not buggy_passed  # any failure on buggy code, valid or not
                    trial["buggy_output"] = buggy_out
                    # Validity-adjusted: only counts as a genuine catch if the test suite is
                    # itself correct (passes against the real, correct implementation).
                    trial["caught_bug"] = bool(valid and not buggy_passed)
            except Exception as e:
                trial["parse_error"] = True
                trial["valid_against_correct"] = False
                trial["caught_bug"] = False
                trial["raw_catch"] = False
                trial["error"] = str(e)
            results.append(trial)
            out_f.write(json.dumps(trial) + "\n")
            out_f.flush()
            print(f"{cond_name:9s} {task['id']:30s} valid={trial.get('valid_against_correct')!s:5s} "
                  f"caught={trial.get('caught_bug')!s:5s}", flush=True)
            time.sleep(1.0)

    out_f.close()

    print("\n=== VALIDITY + CATCH RATES ===")
    for cond_name in CONDITIONS:
        subset = [r for r in results if r["condition"] == cond_name]
        n_valid = sum(1 for r in subset if r["valid_against_correct"])
        n_caught = sum(1 for r in subset if r["caught_bug"])
        n_raw_catch = sum(1 for r in subset if r["raw_catch"])
        print(f"{cond_name:9s}: valid {n_valid}/{len(subset)}  "
              f"catch(validity-adjusted) {n_caught}/{len(subset)}  "
              f"raw_catch(any failure) {n_raw_catch}/{len(subset)}")
    print("\nProviders used:", provider_used)


if __name__ == "__main__":
    main()
