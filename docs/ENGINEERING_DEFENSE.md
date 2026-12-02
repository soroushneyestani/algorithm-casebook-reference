# Engineering defense worksheet

Use this worksheet to make a review reproducible. Choose a case from the [casebook index](CASEBOOK_INDEX.md), configure a timed attempt using the [practice protocol](PRACTICE_PROTOCOL.md), and save the attempt and notes locally. Keep a clean copy of the bundled solution tests for comparison.

## Defense prompts

1. Restate the problem, the legal inputs, and the output without looking at the implementation.
2. Walk through a small, hand-computable example. Give both the baseline and the optimized result.
3. Explain why the chosen algorithm follows from the constraints. Identify the data structure that makes the expensive step cheaper.
4. State the invariant or recurrence. Explain initialization, preservation and termination, or derive the base case and transition.
5. Derive time and auxiliary memory. Include allocations, validation work and input-size variables that change the bound.
6. Design a fixture that distinguishes a correct solution from a plausible boundary bug. Predict the output before running the test.
7. Implement the follow-up in separate scratch source. Record what you used and distinguish independently written code from anything supplied by others or AI.
8. Reproduce the deliberate defect on a local copy. Give a failing test, explain the root cause, and show that the repaired variant passes.
9. Discuss a different algorithm under changed constraints. State the extra work, assumptions or information it needs.

## Case-specific exercises

| Case | Counterexample to reason about | Independent follow-up | Deliberate defect to diagnose |
| --- | --- | --- | --- |
| [Calibration pair counting](../cases/charge_pairs.md) | Distinct indices with equal offsets and a sum exactly at a bound. | Return counts for several queries over the same sorted input. Explain whether preprocessing pays off. | Count sums strictly below the upper bound. Find the smallest fixture where this drops a valid pair, then fix the comparison. |
| [Capture window selection](../cases/clean_span.md) | Two maximum-length valid windows with different starts. | Return both the chosen span and its actual number of marked readings. | Replace the best span when a new span merely ties its length. Show how that breaks the ordering rule. |
| [Archive batch capacity](../cases/batch_capacity.md) | A package whose size alone equals the candidate capacity. | Recover one optimal contiguous partition in addition to the capacity. | Force a new batch at exact capacity. Compare against a two-package fixture whose combined size equals the cap. |
| [Minimum Hops for a Relay Signal](../cases/signal_hops.md) | A directed cycle plus a destination reachable only with the arrows reversed. | Return a path as well as a hop count and define the order for equal-length paths. | Remove visited-node tracking and trace what happens on an unreachable cyclic graph. Repair the visit rule and add a finite regression test. |
| [Scheduling Calibration Audits](../cases/audit_slots.md) | Two short intervals that touch at an endpoint, with a longer overlapping interval. | Assign weights to intervals and compute the maximum nonoverlapping weight. Explain which proof would change. | Reject intervals whose start equals the previous end. Show that this loses a valid adjacent interval, then repair it. |
| [Minimum Battery Cost Along a Survey Route](../cases/battery_route.md) | A negative checkpoint cost that makes an extra stop worthwhile. | Recover an optimal route and specify how to break equal-cost ties. | Ignore the two-step predecessor in the transition. Add a fixture where that move strictly reduces the best route cost. |

Record observed outcomes separately for correctness, reasoning, and communication. Use the [assessment rubric](ASSESSMENT_RUBRIC.md) and mark unanswered prompts unassessed. A reviewer can repeat the tests and critique the explanation while preserving which parts of the work were assisted.
