# Minimum Battery Cost Along a Survey Route

**Pattern:** Dynamic programming · **Difficulty:** Foundational

**Concepts:** Recurrences, acyclic state, rolling memory

**Learning objective:** Turn path enumeration into a recurrence and identify
which state must survive to the next step.

## Problem

A survey rover advances along ordered checkpoints by one or two positions per
move. It starts immediately before the first checkpoint and finishes
immediately after the last one. Landing on a checkpoint may consume a charge
credit or recover one. A checkpoint that the rover skips costs nothing.
Find the minimum total signed charge cost of reaching the finish.

- Input is a list or tuple of up to 100,000 signed 32-bit integers. Each value
  is the cost of landing on its checkpoint. The start and finish positions are
  free. The finish must be reached exactly and the rover only moves forward.
- Output is that minimum total. Negative totals are valid. An empty route has
  minimum cost zero. Total costs can exceed the signed 32-bit range.
- The model does not check intermediate battery capacity, clamp credit, or
  return a path. Multiple optimal paths give the same total. Unsupported input
  shape, values outside the domain, Boolean costs, and oversize inputs raise
  `ValueError`.

For `(8, -3, 6, -2)`, the rover can jump to the second checkpoint, then to the
fourth, then to the finish. Its cost is `-5`. For `[4]` it jumps directly from
start to finish for zero cost. For `[-4]` it lands on the checkpoint to earn the
credit and finishes with cost `-4`.

## Reasoning

Enumerating routes repeats the same suffix work, since two paths that reach the
same position face the same legal futures. A tabulated baseline records the
best cost to each position as it walks forward. To land at a checkpoint, pay
its cost after reaching the cheaper of the two allowed predecessor positions.

The optimized version keeps only the two most recent totals. The recurrence
never needs to revisit older entries. For example, on `[2, 6, 30, 11]` the
cheapest-next greedy rule begins at the first cost 2 and later pays 6 and 11,
totaling 19. Skipping the first checkpoint and landing at costs 6 and 11 yields
17.

## Correctness

Label the start position 0, the checkpoints 1 through `n`, and the finish
`n+1`. The minimum cost at position 0 is zero. Position 1 has one predecessor
because the rover starts at 0. For every checkpoint position `i >= 2`, the
last step arrived from `i-1` or `i-2`. The cheapest path ending at `i`
therefore pays the cost at `i` plus the smaller optimal predecessor total.
Both steps advance, so each predecessor has already been solved and negative
credits create no cycles. A path reaching the finish at `n+1` must arrive from
`n` or `n-1` when at least one checkpoint exists. For an empty route it
finishes in one step from 0.

The rolling variables equal the same two predecessor optima as the table
immediately before each update. The update discards the older value and keeps
the newer one alongside the result just computed. The final minimum is
identical to the table result.

## Complexity

With `n` checkpoints, validation checks each cost once and the algorithm
performs a constant number of operations per checkpoint. Both implementations
take `O(n)` time. The magnitude of a total occupies at most 48 bits at the
stated bound because at most 100,000 magnitudes of at most `2³¹` can
accumulate. Python integers hold these exact values.

The baseline allocates `O(n)` auxiliary space for the table. The rolling
solver uses `O(1)` auxiliary space and accesses the original input by index,
so no slice of the costs is allocated. Neither implementation uses a recursion
stack. The output is one total.

## Verification

Run `python -B -m unittest discover -s tests -p test_battery_route.py`.
The tests cover the empty and single-checkpoint routes, negative credits,
signed integer bounds, totals outside signed 32-bit range, invalid inputs, and
the 100,000-checkpoint limit. An exhaustive route enumerator verifies both
solvers on all 364 sequences of length 0 through 5 built from `-2, 0, 3`.
Another 300 trials from seed `4607` compare the table and rolling results.
The verification workflow runs this suite with the other case tests.

[Implementations](../casebook/solutions/battery_route.py) ·
[Tests](../tests/test_battery_route.py) · [Verification workflow](../docs/TESTING.md)

## Interview practice

**Short answer.** Record the best total for reaching a position. It is the
landing cost plus the cheapest predecessor total. Only two positions affect
the next update.

**Technical explanation.** Draw the start and finish as free positions. Name the
table state, justify both predecessor choices, and show how a single negative
checkpoint exposes an incorrect assumption that skipping it is always best.
Explain why the rolling update must read both previous values before replacing
either one.

**Pitfalls and follow-ups.** Explain what changes if only jumps of length 2 or 3
are allowed, or if the required output includes a minimizing path. Discuss why
including a capacity restriction would change which paths to the same position
have the same future choices.

**Worksheet.** Work through a route with alternating positive cost and
negative credit. Then alter the code to return the total at the last
checkpoint. Find a fixture where that total is higher than reaching the
finish by skipping the last checkpoint and repair the terminal step.
