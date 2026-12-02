# Scheduling Calibration Audits

**Pattern:** Greedy · **Difficulty:** Intermediate

**Concepts:** Interval sorting, dynamic programming, exchange arguments

**Learning objective:** Prove when choosing the option that finishes earliest
preserves an optimal schedule.

## Problem

A laboratory has a single portable calibrator. Teams propose fixed time slots
for their equipment audits. Each audit occupies the calibrator from the
inclusive start tick to the exclusive end tick. Find the largest number of
proposals one calibrator can serve.

- Input is a list or tuple of two-item slots. Slots can be lists or tuples.
  Start and end are signed 32-bit integers with `start < end`.
- Two slots are compatible when one ends at or before the other's start.
  Negative ticks are offsets from a chosen reference. Identical proposals can
  appear but at most one copy can be accepted because the interval is nonempty.
- Output is the maximum count. An empty input returns zero. There is no
  requirement to reconstruct a schedule. Equal-quality schedules need no
  explicit tie-breaking rule.
- Invalid shapes, zero-length or reversed slots, out-of-range ticks, floating
  points, and Booleans raise `ValueError`. Input order and data stay unchanged.

For `[(1, 9), (0, 3), (3, 7), (7, 9), (2, 6)]`, the maximum count is 3. The
sequence `(0, 3), (3, 7), (7, 9)` is feasible because the earlier audit leaves
the calibrator free at each boundary.

## Reasoning

The baseline sorts by start tick. For each proposal, compute the best chain
ending there by trying every earlier compatible proposal as its predecessor.
This keeps audit scheduling separate from its greedy optimization and supplies
a useful reference for small fixtures.

The optimized version sorts by end tick and takes the first compatible
proposal in that order. The relevant state is the tick when the calibrator
becomes free. A short interval can overlap two longer ones that would
otherwise fit, so duration alone is insufficient. Earliest
start also fails when the first proposal occupies the whole time range.

## Correctness

For the baseline, an optimal schedule ending at proposal `j` either has no
predecessor or ends a smaller optimal chain at a proposal `i` with
`end[i] <= start[j]`. Positive interval length implies
`start[i] < start[j]`, so the predecessor is already tabulated.
Adding proposal (j) to each eligible predecessor and keeping the largest count
enumerates the only ways to end a valid chain there. The best endpoint gives
the optimum, and an empty collection has no endpoint.

For the greedy rule, let `g` be the compatible proposal with earliest finish
at the current free tick. An optimal continuation whose first proposal is `o`
can use `g` in its place because `end[g] <= end[o]`. Every
subsequent proposal was free to start after `o`, so it remains free to start
after `g`. This preserves the number of accepted proposals. Repeating the
exchange on the remaining schedule proves optimality. Proposals discarded
while scanning by end tick cannot become eligible later because the free tick
only advances.

## Complexity

Let `n` be the number of proposals. Checking their shapes and fixed-width
endpoints costs `O(n)`. Both implementations sort a new list in
`O(n log n)` worst-case time and use `O(n)` auxiliary storage for the
sorted list and sort workspace.

After sorting, the baseline checks all `n(n-1)/2` predecessor pairs and stores
`n` chain counts. The total time is `O(n²)` and auxiliary space is `O(n)`.
The greedy solver makes one linear pass with two scalar state variables for
overall `O(n log n)` time and `O(n)` auxiliary storage. The scalar result
does not require materializing the selected schedule.

## Verification

Run `python -B -m unittest discover -s tests -p test_audit_slots.py`.
The tests cover empty input, duplicates, nesting, touching endpoints, negative
and extreme ticks, equal finish times, invalid slots, and caller data
preservation. For each of the 64 collections of distinct intervals drawn from
the endpoints `-1, 0, 1, 2`, the tests enumerate every candidate subset and
compare the optimum to both implementations. Another 350 trials from seed
`4603` compare the baseline and greedy counts for unsorted and repeated slots.
The verification workflow runs this suite with the other case tests.

[Implementations](../casebook/solutions/audit_slots.py) ·
[Tests](../tests/test_audit_slots.py) · [Verification workflow](../docs/TESTING.md)

## Interview practice

**Short answer.** Sort proposals by finish time and select each one that starts
at or after the last finish. Finishing earlier leaves at least the same choices
for the remaining schedule.

**Technical explanation.** Begin with the predecessor recurrence, then show
why an optimal schedule can exchange its first eligible audit for the
earliest-finishing proposal. State why equal finish times preserve the same
future choices and why a touching boundary is compatible.

**Pitfalls and follow-ups.** Give a counterexample to earliest start and
shortest duration. Ask whether the exchange still holds if audits have unequal
value, if the calibrator needs a cooldown, or if multiple calibrators are
available.

**Worksheet.** List the selected intervals for a fixture with equal end ticks.
Change the compatibility check to require a strict gap and find the smallest
fixture that exposes the defect. Explain both the wrong and the intended
schedule under the half-open contract.
