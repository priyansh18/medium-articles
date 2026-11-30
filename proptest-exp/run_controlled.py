"""Controlled follow-up: the first run (run_experiment.py, provider='auto') showed a
validity-rate gap between conditions (unit 10/14 valid vs property 8/14 valid) that turned
out to be confounded by provider -- Gemini's free-tier rate limit meant all 14 'unit' trials
and 8 of 14 'property' trials landed on Gemini, while the other 6 'property' trials fell
through to local Ollama (llama3.1:8b), which was invalid on all 6. That's a provider effect,
not necessarily a test-style effect.

This script removes the confound: a full 2x2 design, 14 tasks x 2 conditions (unit/property)
x 2 providers forced explicitly (gemini, ollama) = 56 trials, same grading as run_experiment.py.
Appends to raw_results.jsonl (the auto-fallback run's 28 trials stay in the same file, tagged
condition/provider, for full transparency -- nothing is deleted or hidden).
"""
import json
import os
import sys
import time

HERE = os.path.dirname(__file__)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "tools"))

from tasks import TASKS  # noqa: E402
from llm_fallback import generate_text  # noqa: E402
from run_experiment import CONDITIONS, build_prompt, extract_code, run_pytest  # noqa: E402

OUT_PATH = os.path.join(HERE, "raw_results.jsonl")


def main():
    out_f = open(OUT_PATH, "a")
    for provider in ["gemini", "ollama"]:
        for cond_name, instructions in CONDITIONS.items():
            for task in TASKS:
                prompt = build_prompt(task, instructions)
                trial = {"task_id": task["id"], "condition": cond_name, "forced_provider": provider}
                try:
                    raw, used = generate_text(prompt, provider=provider)
                    trial["provider"] = used
                    trial["raw_response"] = raw
                    test_code = extract_code(raw)
                    trial["extracted_test_code"] = test_code
                    if "def test_" not in test_code:
                        trial["parse_error"] = True
                        trial["valid_against_correct"] = False
                        trial["caught_bug"] = False
                        trial["raw_catch"] = False
                        trial["note"] = "no 'def test_' found -- parse failure"
                    else:
                        trial["parse_error"] = False
                        valid, valid_out = run_pytest(task["correct_code"], test_code)
                        trial["valid_against_correct"] = valid
                        trial["valid_output"] = valid_out
                        buggy_passed, buggy_out = run_pytest(task["buggy_code"], test_code)
                        trial["raw_catch"] = not buggy_passed
                        trial["buggy_output"] = buggy_out
                        trial["caught_bug"] = bool(valid and not buggy_passed)
                except Exception as e:
                    trial["parse_error"] = True
                    trial["valid_against_correct"] = False
                    trial["caught_bug"] = False
                    trial["raw_catch"] = False
                    trial["error"] = str(e)
                out_f.write(json.dumps(trial) + "\n")
                out_f.flush()
                print(f"[controlled] {provider:7s} {cond_name:9s} {task['id']:30s} "
                      f"valid={trial.get('valid_against_correct')!s:5s} caught={trial.get('caught_bug')!s:5s}",
                      flush=True)
                time.sleep(1.0 if provider == "gemini" else 0.2)
    out_f.close()


if __name__ == "__main__":
    main()
