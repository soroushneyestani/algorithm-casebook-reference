# Algorithm Casebook index

| Pattern | Difficulty | Case | Decision to defend |
| --- | --- | --- | --- |
| Two pointers | Intermediate | [Calibration pair counting](../cases/charge_pairs.md) | Subtract two cumulative counts and discard an impossible suffix |
| Sliding window | Foundational | [Capture window selection](../cases/clean_span.md) | Repair the window only as much as the flag budget requires |
| Binary search | Intermediate | [Archive batch capacity](../cases/batch_capacity.md) | Search a monotone feasibility predicate |
| Graph traversal | Intermediate | [Minimum Hops for a Relay Signal](../cases/signal_hops.md) | Queue discovery in increasing distance |
| Greedy | Intermediate | [Scheduling Calibration Audits](../cases/audit_slots.md) | Exchange the first chosen interval for an earlier finish |
| Dynamic programming | Foundational | [Minimum Battery Cost Along a Survey Route](../cases/battery_route.md) | Retain only the predecessor states the recurrence reads |

Use `python -B -m casebook list --by pattern` for alphabetical pattern order,
or `python -B -m casebook list --by difficulty` for the foundational cases
first. Each entry contains both implementations, a test link and a practice
worksheet.
