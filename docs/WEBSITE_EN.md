# Algorithm Casebook

A useful algorithm explanation gives the reader enough information to reject a
wrong solution. It states the contract, makes a baseline executable, explains
which part of the work can be removed and shows the inputs that would invalidate
the reasoning. Algorithm Casebook brings those steps together for interview
practice and technical reviews.

## Six decisions to defend

| Case | Baseline | Improved solution |
| --- | --- | --- |
| Calibration pair counting | Enumerate index pairs in `Θ(n²)` time and `O(1)` auxiliary space | Count pairs at two thresholds with monotone pointers in `Θ(n)` time and `O(1)` space |
| Capture window selection | Rescan segments from each start in `Θ(n²)` worst-case time and `O(1)` space | Advance each boundary at most `n` times for `Θ(n)` time and `O(1)` space |
| Archive batch capacity | Evaluate contiguous cuts using rolling dynamic programming in `O(p n²)` time and `O(n)` space | Binary-search a feasible capacity in `O(n (1 + log(S - M + 1)))` time and `O(1)` space |
| Minimum hops for a relay signal | Expand reachability in rounds in `O(V (V + E))` time and `O(V)` space | Traverse by breadth-first search in `O(V + E)` time and `O(V)` space |
| Scheduling calibration audits | Check earlier compatible intervals in `O(n²)` time and `O(n)` space | Sort by finish and select greedily in `O(n log n)` time and `O(n)` space |
| Minimum battery cost along a survey route | Store all predecessor totals in `O(n)` time and `O(n)` space | Keep just two totals for `O(n)` time and `O(1)` space |

Here `n` is the number of items, `V` the vertex count, and `E` the number of
adjacency entries. In the batching case, `p = min(k, n)` for batch limit
`k`. Positive loads sum to `S` and the largest load is `M`. Space figures
exclude the supplied input.

## Walk through the calibration case

Given sorted readings `[-8, -3, -3, 4, 9]`, count distinct index pairs with
sums in `[1, 6]`. The answer is **5**. The first reading pairs with `9`,
and each occurrence of `-3` pairs with both `4` and `9`. Sorting is a
precondition and is checked. Duplicates retain their index identity and the
input is left untouched.

The reference checks every `i < j`. The improved solution computes the
number of sums at most `6` (9) and subtracts the number at most `0` (4). For one
threshold, consider the smallest and largest unprocessed readings. If their
sum is within the threshold, the left reading pairs with every eligible index
up to the right boundary. Count that block and advance left. Otherwise the
right reading cannot pair with any remaining index, so move right inward.
The decisions count or discard disjoint pairs, and each step reduces the
remaining range. The integer-domain lower endpoint is handled by subtracting
one, with Python integers avoiding fixed-width underflow in that arithmetic.

## From proof to reproducible evidence

Every case links to two plain Python functions and a dedicated unittest module.
Direct expected results guard against a shared error in both algorithms.
Boundary and malformed inputs test the contract. Bounded exhaustive inputs and
seeded differential comparisons check cases where both implementations are
practical. These test sets complement mathematical arguments and cover finite
inputs. The catalog validator checks IDs, source and test references, case
sections, local links and worksheet coverage. It cannot independently verify
authorship or the soundness of a proof.

```sh
python -B -m casebook list --by pattern
python -B -m casebook test charge_pairs
python -B -m casebook test
python -B -m casebook validate
python -B -m casebook practice demo charge_pairs --out bin/practice/calibration.json
```

The tool runs on CPython 3.13 without external packages. The Windows and Ubuntu
CI matrix exercises the verifier and the Git-bound source archive. A clean
ZIP extraction can run `python -B scripts/verify.py`. Inputs are synthetic
and runtime is bounded by the chosen test sizes.

## Practice and honest assessment

The demo writes UTC timestamps, monotonic elapsed time and the observed bundled
test outcome. It labels the record as an automated demonstration and leaves
human skill unassessed. The elapsed time includes process and test setup, so it
supports reproducibility rather than comparative performance claims.

For a practice session, generate a worksheet, start the timer, work through an
attempt and record the result. Declare the tools and assistance allowed and
used. The rubric separates correctness from reasoning, complexity, edge cases,
communication and time management. The recorder documents declarations and
does not proctor a participant. The [solution review](SOLUTION_REVIEW.md)
assesses the bundled implementations. The [defense worksheet](ENGINEERING_DEFENSE.md)
asks the learner to justify each decision and repair a plausible defect.

[Case index](CASEBOOK_INDEX.md) · [Practice protocol](PRACTICE_PROTOCOL.md) ·
[Testing](TESTING.md) · [Source candidate notes](releases/v0.1.0.md)
