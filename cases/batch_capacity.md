# Archive batch capacity

Binary search on an answer · Intermediate. Practice identifying a monotone decision predicate and proving the greedy procedure that evaluates it.

## Problem

An archive writer receives a fixed sequence of descriptor sizes in synthetic storage units. It writes the descriptors in order into at most `max_batches` nonempty batches. A batch contains consecutive descriptors, and an individual descriptor stays whole. Return the smallest possible peak batch load.

The sizes are a list or tuple of up to 100,000 positive signed 32-bit integers. `max_batches` is an integer between `1` and `100,000` inclusive. A nonempty archive returns a positive integer capacity. An empty archive returns `0`. The functions preserve the input sequence. Wrong types, including booleans, raise `TypeError`. Excessive lengths and values outside the declared ranges raise `ValueError`.

For `[8, 3, 6, 2, 9]` with at most three batches, capacity `11` fits `[8, 3]`, `[6, 2]`, and `[9]`. At capacity `10`, the longest contiguous prefixes give `[8]`, `[3, 6]`, `[2]`, and `[9]`. The greedy feasibility proof below explains why no three-batch partition can improve that capacity. For `[6, 2, 7, 3, 5]` with at most three batches, the capacity is `8`.

## Reasoning

The baseline uses dynamic programming. For an endpoint `i`, a state records the optimal peak capacity of the first `i` descriptors with exactly `g` batches. Work through every possible cut before the final batch. Compare the larger of the preceding state's optimal peak and the final batch's load. Prefix sums make that load constant-time to calculate. The implementation retains just the previous and current rows.

The optimized approach changes the question to whether a fixed capacity can cover the sequence within the batch limit. Greedily fill each batch with the longest prefix that fits. Every capacity between the maximum individual size and the total size is a possible search probe. Feasibility is monotonic because a partition that fits one capacity also fits every larger capacity. Binary search finds the first feasible capacity.

Exhaustive cut enumeration is feasible for tiny fixtures. It has combinatorial cost for longer lists. Dynamic programming shares subproblem results. It also offers a path to recover the cuts with extra storage. The optimized interface returns only the capacity.

## Correctness

With positive sizes, splitting a nonempty batch into two nonempty batches cannot increase the maximum load. Any feasible partition with fewer than `min(max_batches, n)` batches can be refined to exactly that many. For the baseline, the one-batch optimum for each prefix is its total. For more batches, every valid final cut partitions a preceding prefix into `g - 1` batches plus the known final load. Using the smallest feasible peak for the preceding prefix minimizes the peak for that cut. Taking the minimum across cuts completes the induction.

For a fixed candidate capacity, after any number of batches the greedy procedure covers at least as long a prefix as any feasible partition using that number of batches. At the induction step, if greedy already reaches the other's next cut, the claim holds. Otherwise, the segment from greedy's endpoint to that cut is a suffix of the other's next batch. Its positive sizes make its load at most that of the other batch, so greedy can cover at least that segment. This proves that greedy uses the minimum feasible batch count for each capacity. The search starts with a lower bound from the largest descriptor and a feasible upper bound from the total. If the midpoint is feasible the first feasible capacity stays at or below it. If infeasible the answer is strictly above it. The integer interval shrinks until a single feasible capacity remains.

## Complexity

For nonempty input, let `n` be the descriptor count, `p = min(max_batches, n)`, `M` be the largest size, and `S` the total. Validation and the prefix scan take `Θ(n)` time. The baseline considers at most `p` rows, `n` endpoints per row, and `n` cuts per endpoint. Its time bound is `O(p n²)` and its auxiliary space is `O(n)` for prefix sums and rolling rows. With one batch, no cuts are needed and the baseline takes `Θ(n)` time. Use it as a reference on small inputs.

The optimized search tries `O(log(S - M + 1))` capacities. Each greedy feasibility check scans at most `n` sizes. With validation and search bounds included, time is `O(n (1 + log(S - M + 1)))` and auxiliary space is `O(1)`. Python represents all intermediate sums exactly. The input limits keep `S` below `2^48`. These operation counts describe growth with input size and capacity range.

## Verification

Inspect the [two implementations](../casebook/solutions/batch_capacity.py) and [contract and differential tests](../tests/test_batch_capacity.py). Tests cover empty inputs, single items, batch limits above the input length, repeated sizes, large positive integers, maximum input length, and invalid sizes. The suite compares both implementations on 240 seeded random cases and 2,369 exhaustive small combinations of sizes and batch limits. See [testing](../docs/TESTING.md) for verification commands.

## Interview practice

**Short explanation.** Fix a capacity, then fill every batch until adding the next descriptor would exceed it. The feasibility result becomes monotonic as capacity increases, so binary search finds the minimum.

**Technical explanation.** Start by proving that the fullest greedy batch cannot leave a larger number of batches to write than an earlier cut would. Next distinguish numeric interval width from the number of descriptors. Derive time by multiplying the number of probes by the work of one feasibility scan.

**Worksheet.** Trace capacities `10` and `11` on `[8, 3, 6, 2, 9]` with three batches. Show how a defective `>= capacity` split can reject a valid exact fit such as `[4, 4]` with one batch. Repair it and explain the search invariant. As an independent extension, return cut positions for a feasible packing at the minimum capacity, then explain the output-space cost.
