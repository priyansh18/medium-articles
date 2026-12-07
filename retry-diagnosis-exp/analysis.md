# Analysis

Source: `raw_results.jsonl`, 277 rows, every row a logged model call plus its pytest grade.

## Baseline

- 257 total cold-start baseline attempts across 19 repeats of the 14-task bank.
- 5 genuine failures (empirical failure rate ~1.9%): `index_slice_bug` (repeat2),
  `accumulator_scope_bug` (repeat2, repeat3, repeat8), `string_format_bug` (repeat18).
  `accumulator_scope_bug` is this model's single most consistent weak spot, failing on 3 of its
  19 cold-start attempts.

## Retry conditions (n=5 each, one retry per failure per condition)

| Condition | Fixed | Still failing | Made worse than baseline |
|---|---|---|---|
| `same` (resend, no info) | 4 | 1 | 0 |
| `error` (raw pytest output) | 5 | 0 | 0 |
| `verifier` (diagnosis, not raw error) | 3 | 2 | 1 |

The `same` and `error` numbers are consistent with this repo's earlier `retry-made-it-worse`
experiment (different task bank, same model): error-aware retry beats blind resend, and blind
resend still fixes most things by chance. That is a confirmation, not a new finding, and the
article built from this data does not present it as one.

## The one case that got worse

`index_slice_bug`, repeat2. Baseline code:

```python
return items[-n:]
```

Fails exactly one test (`n=0`, since `items[-0:]` is the whole list, not empty). The diagnosis
call wrote: *"The root cause of the bug in the proposed fix is that it does not handle the case
where `n` is greater than or equal to the length of the `items` list..."* -- naming the wrong
edge case (the real failure is `n=0`, not `n >= len(items)`). Handed that wrong diagnosis, the
retry produced:

```python
return items[-max(0, len(items) - n):]
```

Which fails two tests, not one: it still mishandles `n=0`, and it newly breaks a case that used
to pass (`baseline_n_failed=1` -> `n_failed=2`, confirmed directly from `raw_results.jsonl`).
Meanwhile, in the same run, both the `same` and `error` retries on this same failure landed on
the same simple, correct fix: `return items[-n:] if n > 0 else []`.

## The two diagnoses that were correct

Two of the five diagnosis calls (`accumulator_scope_bug` repeat3 and repeat8) named the actual
root cause correctly, and both of those retries passed cleanly (`n_failed: 0`). The failure mode
is specific to a wrong diagnosis being trusted downstream, not to the diagnosis step itself
being useless in every case.

## Honest limits

Five failures, not fifty. One local 8B model, one task bank, one diagnosis-prompt template. This
does not claim the diagnosis-first pattern is bad in general, only that on this run, with this
setup, it underperformed simply forwarding the raw error, and that the failure mode (a
confidently wrong diagnosis making things worse) is real and reproducible from the raw log, not
inferred.
