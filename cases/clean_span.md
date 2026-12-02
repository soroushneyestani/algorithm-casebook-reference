# Capture window selection

Sliding window · Foundational. Practice recognizing when a window can shrink monotonically and how to preserve a deterministic tie rule.

## Problem

A capture tool records one quality flag for each sample of a synthetic signal. The review panel can display a contiguous part of the recording and tolerate a chosen number of flagged samples. Return the longest display window within that allowance. For equal lengths, choose the earliest start.

The readings are a list or tuple of up to 100,000 booleans. `True` indicates a flagged sample. The allowance is an integer from `0` through `100,000`. The function returns zero-based `(start, end)` with exclusive `end`. It returns `(0, 0)` when no nonempty window qualifies. Neither function changes the readings. Wrong types raise `TypeError`, including integer readings and boolean allowances. An out-of-range length or allowance raises `ValueError`.

For `[True, False, False, True, False, False, True, False]` with allowance `1`, the result is `(1, 6)`. These five samples include only the flag at index `3`. For `[False, True, False]` with allowance `0`, the first reading wins the length-one tie and the result is `(0, 1)`.

## Reasoning

The baseline starts a fresh scan at each index, accumulates flags, and stops expanding a candidate once the budget is exceeded. Reading starts in ascending order lets a strict improvement rule retain the earliest optimum.

The optimized version maintains one window with a left boundary and running flag count. Add the next sample, then discard leftmost samples until the count is within the allowance. Consider the resulting suffix as a candidate. Each future sample can only increase the flag count of every window that previously failed.

An alternative precomputes prefix flag sums, then binary-searches the longest permissible end for each start. That uses `O(n)` auxiliary storage and `O(n log n)` time. If the task needs the exact number of flags in arbitrary query ranges, the prefix array remains useful.

## Correctness

The baseline checks valid prefixes of every suffix. Once a prefix has too many flags, every extension of that prefix also exceeds the allowance. This lets the baseline stop without missing a possible improvement.

For the optimized version, after adding each reading, the shrinking loop keeps the flag count equal to the flags in the active slice. Any previously discarded start remains infeasible after an addition because the flags are nonnegative contributions. Every start newly passed by the shrinking loop also fails at the current end. The loop can always reach the empty slice, so it terminates at the smallest feasible start. This is the longest permissible suffix at the current end. Taking the longest across ends gives a globally optimal window. For equal lengths, an earlier end implies an earlier start. Scanning ends in increasing order and updating strictly on a longer window preserves the tie rule.

## Complexity

Let `n` be the number of readings. The baseline can visit every start and end when the recording is entirely clean, for `Θ(n²)` time. If the allowance is zero and every reading is flagged, each start requires only one step, giving `Θ(n)` time. Validation scans all input once. In the optimized version, the outer step handles each sample once and the left boundary advances at most `n` times in total. The nested control flow therefore takes `Θ(n)` time, including validation. Both versions use `O(1)` auxiliary space and return two indices without copying the window.

The input contract assumes flags cannot contribute negative cost. A signed charge could make a previously invalid start useful again, so the shrinking invariant would need to change.

## Verification

Read the [two implementations](../casebook/solutions/clean_span.py) and [contract and differential tests](../tests/test_clean_span.py). Tests check no eligible readings, equal-length ties, the exclusive end, operand types, and the maximum accepted input length. A seeded generator checks 240 cases against the baseline. Exhaustive comparison covers 2,048 small reading and allowance combinations. See [testing](../docs/TESTING.md) for verification commands.

## Interview practice

**Short explanation.** Extend to the right once per sample. When the allowance is exceeded, move the start forward until the suffix becomes valid. Keep the longest valid suffix encountered.

**Technical explanation.** Explain why the number of flags never decreases as a fixed-start window expands. Then derive linear total work from the number of monotonic left-boundary moves. Explain why strict comparison preserves the earliest start.

**Worksheet.** Trace the optimized window on `[True, False, True, True, False]` with allowance `1`, marking `start`, `end`, flag count, and best window. Repair a version that uses `>=` to update the best window and demonstrate the failure on `[False, True, False]` with allowance `0`. As a follow-up, derive a variant with nonnegative integer flag costs and give a counterexample to the same loop under signed costs.
