# Algorithm Casebook specification

Algorithm Casebook takes a reviewer from an original problem and input contract
through baseline and optimized solutions, correctness, complexity, tests and
practice. The primary scenario counts compatible pairs of signed calibration
offsets with a nested-loop baseline and a two-pointer improvement.

## Scope

| Case ID | Pattern | Observable behavior |
| --- | --- | --- |
| `charge_pairs` | Two pointers | Count index pairs with sums in an inclusive band |
| `clean_span` | Sliding window | Find the earliest longest acceptable segment |
| `batch_capacity` | Binary search | Find the minimum feasible batch capacity |
| `signal_hops` | Graph traversal | Find the minimum number of directed relay hops |
| `audit_slots` | Greedy | Count the maximum compatible calibration intervals |
| `battery_route` | Dynamic programming | Minimize route cost with one- or two-step moves |

Use synthetic inputs and original descriptions, reasoning and tests. Each case
defines argument types, rejection behavior, result semantics and examples.
The cases are importable as Python modules. Use the catalog to discover cases,
run their tests and find the corresponding Markdown.

## Acceptance

- Each case gives a baseline, an optimized approach, a correctness argument,
  a complexity derivation, applicable boundary and misuse tests, and an
  interview worksheet. Use fixed-seed comparison against the baseline.
- Catalog verification detects duplicate IDs, missing artifacts, blank required
  sections, invalid local links, and incomplete or invalid practice content.
- Timed demonstrations use actual wall and monotonic clocks, run bundled tests,
  and preserve results. Human practice uses separate participant-declared
  records. Review solution reasoning without attributing individual skill.
- Run the verifier on Windows and Ubuntu, validate the eligible source ZIP
  against its exact Git commit, and keep hosted evidence tied to the tested
  commit and event. Scan reachable history for secrets.
- Retain the command guide, Persian education, original articles and source
  licensing notices. The casebook has no account system or hosted judge.
