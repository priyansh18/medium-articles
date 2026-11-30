"""Sanity check: confirm every task's buggy_code genuinely disagrees with correct_code on at
least one probe input, by actually exec'ing both implementations. A task whose bug never shows
up on any probe would be a dead/meaningless defect -- none should be."""
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))
from tasks import TASKS


def call(code_str, func_name, probe):
    ns = {}
    exec(code_str, ns)
    fn = ns[func_name]
    args = probe if isinstance(probe, tuple) else (probe,)
    return fn(*args)


if __name__ == "__main__":
    all_bugs_real = True
    for t in TASKS:
        func_name = t["signature"].split("(")[0].replace("def ", "").strip()
        disagreement_found = False
        for probe in t["probes"]:
            try:
                correct_out = call(t["correct_code"], func_name, probe)
            except Exception as e:
                correct_out = ("RAISED", type(e).__name__)
            try:
                buggy_out = call(t["buggy_code"], func_name, probe)
            except Exception as e:
                buggy_out = ("RAISED", type(e).__name__)
            if correct_out != buggy_out:
                disagreement_found = True
        status = "ok (bug disagrees with correct impl on >=1 probe)" if disagreement_found else "BUG NOT REAL (no probe disagreement!)"
        if not disagreement_found:
            all_bugs_real = False
        print(f"{t['id']:30s} {func_name:20s} {status}")
    print()
    print("ALL BUGS REAL:", all_bugs_real)
