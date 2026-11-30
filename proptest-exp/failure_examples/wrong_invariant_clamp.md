# Failure example: a plausible-looking but wrong invariant (`clamp`, property condition)

Task: `clamp(value, lo, hi)` clamps `value` to the closed range `[lo, hi]`.

The model's generated Hypothesis test file (relevant excerpt):

```python
@given(st.integers(), st.integers(), st.integers())
def test_clamp_invariant(value, lo, hi):
    """ Clamp value to the range [lo, hi] """
    assert lo <= clamp(value, lo, hi) <= hi

@given(st.integers(), st.integers(), st.integers())
def test_clamp_min(value, lo, hi):
    """ Clamp value to the range [lo, hi] (min value) """
    assert clamp(value, lo, hi) == min(lo, value)

@given(st.integers(), st.integers(), st.integers())
def test_clamp_max(value, lo, hi):
    """ Clamp value to the range [lo, hi] (max value) """
    assert clamp(value, lo, hi) == max(value, hi)
```

`test_clamp_invariant` is correct. `test_clamp_min` and `test_clamp_max` are not: they assert
`clamp(value, lo, hi) == min(lo, value)` and `== max(value, hi)`, neither of which is the actual
clamp semantics. Running `test_clamp_max` against the real, correct `clamp` implementation fails
immediately:

```
value = 0, lo = 0, hi = 1
    assert clamp(value, lo, hi) == max(value, hi)
E   assert 0 == 1
E    +  where 0 = clamp(0, 0, 1)
E    +  and   1 = max(0, 1)
```

This is counted as an invalid test suite (`valid_against_correct = False`) and discarded before the
buggy implementation is ever run, per `caught_bug`'s definition in `run_experiment.py`. It is the
single most common failure mode found across the 44 invalid property-test completions in this
experiment's raw data (34 of 44): a test that runs cleanly, uses Hypothesis correctly, and reads as
reasonable on a skim, but states a general claim about the function's behavior that is simply false.
It is a harder failure to catch by code review than a missing import or an invented API call, because
nothing about the test file itself looks broken.
