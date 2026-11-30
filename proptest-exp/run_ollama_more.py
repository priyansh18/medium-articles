"""Finish repeat3 (24 trials remained after a cut-short prior session) and add
repeat4, both ollama-only (local, free, unlimited -- Gemini's free tier is
quota-exhausted for the rest of today, confirmed live via a 429
RESOURCE_EXHAUSTED response logged in raw_results.jsonl's controlled-gemini
block). Each row gets an explicit "repeat_tag" field so later analysis never
has to reverse-engineer run boundaries from file position again.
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


def run_one_repeat(tag, out_f, skip_unit_ids=()):
    for cond_name, instructions in CONDITIONS.items():
        for task in TASKS:
            if cond_name == "unit" and task["id"] in skip_unit_ids:
                continue
            prompt = build_prompt(task, instructions)
            trial = {"task_id": task["id"], "condition": cond_name,
                      "forced_provider": "ollama", "repeat_tag": tag}
            try:
                raw, used = generate_text(prompt, provider="ollama")
                trial["provider"] = used
                trial["raw_response"] = raw
                test_code = extract_code(raw)
                trial["extracted_test_code"] = test_code
                if "def test_" not in test_code:
                    trial["parse_error"] = True
                    trial["valid_against_correct"] = False
                    trial["caught_bug"] = False
                    trial["raw_catch"] = False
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
            print(f"[{tag}] ollama {cond_name:9s} {task['id']:30s} "
                  f"valid={trial.get('valid_against_correct')!s:5s} caught={trial.get('caught_bug')!s:5s}",
                  flush=True)
            time.sleep(0.2)


def main():
    out_f = open(OUT_PATH, "a")
    already_done_unit = {"clamp_range", "is_palindrome_normalized", "dedupe_preserve_order", "merge_sorted"}
    run_one_repeat("repeat3", out_f, skip_unit_ids=already_done_unit)
    run_one_repeat("repeat4", out_f)
    out_f.close()


if __name__ == "__main__":
    main()
