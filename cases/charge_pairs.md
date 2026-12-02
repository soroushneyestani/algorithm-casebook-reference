# Calibration pair counting

Two pointers · Intermediate. Practice deriving a counting invariant that replaces a nested scan with two linear passes.

## Problem

A calibration bench exports a sorted sequence of signed sensor offsets. Combining two different readings creates a candidate calibration with an offset equal to their sum. Count the candidates whose combined offset lies in the inclusive band `[low, high]`.

Both functions accept a list or tuple of up to 100,000 signed 32-bit integers in nondecreasing order. The bounds are signed 64-bit integers satisfying `low <= high`. A candidate uses two distinct indices `i < j`, so equal values at different indices can contribute multiple pairs. The return value is an integer. The input sequence stays intact. A wrong type raises `TypeError`. An unsorted sequence, unsupported size or width, or reversed band raises `ValueError`. Booleans are outside the integer contract.

For `[-8, -3, -3, 4, 9]` and band `[1, 6]`, the answer is `5`. The first and last readings make `1`. Each `-3` also pairs with `4` to make `1` and with `9` to make `6`. The singleton band `[0, 0]` finds six pairs in four zero readings. An empty or single-reading sequence yields `0`.

## Reasoning

The baseline visits each `i < j` and directly checks the interval. This gives a small-input oracle with a direct mapping to the contract.

Define `C(t)` as the number of pairs with sum at most `t`. It grows monotonically with `t`. With integer sums, the answer is `C(high) - C(low - 1)`. To calculate one `C(t)`, keep one index at either edge of the remaining sorted slice. If the extreme pair fits, group all valid pairs using its left endpoint. Otherwise, discard the right endpoint from the remaining slice.

Another option is to use two binary searches for the valid partner-index interval after each left endpoint. That needs `O(n log n)` time with `O(1)` auxiliary space. A sorting wrapper could accept unsorted data by sorting a copy because permutation preserves pair count. It would add sort time and allocation and would change the current input-validation contract.

## Correctness

The baseline counts each unordered index pair once by enumerating the unique representation with the smaller index first.

In each `C(t)` pass, every pair reaching outside `[left, right]` has already been counted or excluded. If `offsets[left] + offsets[right] <= t`, sorted order guarantees that all `right - left` pairs from `left` to a later index in the slice fit. Count exactly those pairs and increment `left`. Otherwise, any earlier index in the slice paired with `right` has a sum at least as large as the failed extreme sum. Drop `right` without adding a count. Each step shrinks the slice, and a slice shorter than two contains no unresolved pair. The two thresholds then subtract precisely the sums below the lower endpoint.

## Complexity

Let `n` be the sequence length. Validation checks types, bounds, and sortedness in one pass. The baseline visits `n(n - 1) / 2` pairs, taking `Θ(n²)` time for nontrivial inputs. Each optimized pass makes at most `n - 1` pointer moves, so the two passes and validation take `Θ(n)` time. Both use `O(1)` auxiliary space for indices, counters, and fixed-size return values. Input storage is separate.

The declared integer widths keep arithmetic costs bounded. Python represents sums of two signed 32-bit extremes, the value just below the signed 64-bit minimum, and the maximum pair count of `4,999,950,000` exactly. A fixed-width port would need a count wide enough for the declared length and special handling when subtracting one from its minimum representable threshold.

## Verification

Inspect the [two implementations](../casebook/solutions/charge_pairs.py) and [contract and differential tests](../tests/test_charge_pairs.py). The tests cover inclusive ends, duplicate values, extreme signed values, a count wider than 32 bits, and invalid input. A seeded generator compares 300 inputs against the baseline. Exhaustive comparison covers 3,696 combinations of small sorted arrays and bands. The maximum-length case exercises the optimized solution directly. See [testing](../docs/TESTING.md) for verification commands.

## Interview practice

**Short explanation.** Count pairs at or below two thresholds. In a sorted slice, one comparison proves the validity of all remaining pairs that use one endpoint.

**Technical explanation.** State the count and exclusion invariant before moving either pointer. Use the maximum remaining partner to decide whether the entire row associated with `left` fits. When that same comparison fails, the minimum remaining partner rules out the entire column associated with `right`. Show how the integer predecessor of `low` keeps both band endpoints inclusive.

**Worksheet.** Restate the index-based contract without code. Trace the first pass on `[-8, -3, -3, 4, 9]` for threshold `6`. Derive the number of pointer moves and explain why the four-zero example exceeds a count of distinct values. Repair a defective version that subtracts `C(low)` by providing a failing fixture and a corrected threshold. As a follow-up, implement a wrapper that handles unsorted input without changing the caller's list, then compare its time and space with the sorted interface.
