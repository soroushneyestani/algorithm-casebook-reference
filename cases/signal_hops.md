# Minimum Hops for a Relay Signal

**Pattern:** Graph traversal · **Difficulty:** Intermediate

**Concepts:** Directed adjacency lists, reachability, FIFO queues

**Learning objective:** Derive why a breadth-first frontier returns an exact
minimum when each edge contributes one hop.

## Problem

A field station sends one calibration message through a network of relays. Each
relay has a list of destinations it can reach in one transmission. A link from
relay 1 to relay 4 conveys no information about the reverse direction. Find the
minimum number of transmissions that carry the message from a chosen source to a
chosen target.

- Input is a nonempty list or tuple of `V` adjacency rows. Row `u` is a list
  or tuple of destinations for relay (u). Source, target, and all destinations
  are integers in `0..V-1`. Repeated destinations and self-links are allowed.
- Output is an integer hop count, or `None` if no directed route exists. A
  relay already holding the message can act as its own target with zero hops.
  When multiple routes are equally short, the hop count is identical. The
  function does not return a route.
- Both solvers validate all rows before searching. Empty graphs, malformed rows,
  out-of-range vertices, floating-point identifiers, and Boolean identifiers
  raise `ValueError`. The caller must keep the graph unchanged during a call.

For `((1, 2, 2), (3,), (2, 3), (4,), (), (4,))`, sending from relay 0 to relay
4 takes 3 hops along `0 → 1 → 3 → 4`. Relay 5 can send to relay 4 directly, but
relay 0 cannot send to relay 5.

## Reasoning

Mark the source reachable. In the baseline, make a copy of the marked set after
each round and scan the graph to extend it by one hop. Only read the marks from
the previous round during expansion. Reading marks written in the current round
could traverse an entire chain in a single pass and make the result depend on
vertex ordering.

The optimized solution uses breadth-first search. A FIFO queue holds discovered
relays whose outgoing edges have yet to be processed. An array combines the
visited check and hop count at each relay. Mark a relay when enqueuing it to
avoid duplicate work even if several edges point to it.

Depth-first discovery order can reach the target by a long path first.
Dijkstra's algorithm can handle nonnegative unequal transmission costs, but
the present contract charges one hop for every transmission.

## Correctness

After round `k`, the baseline marks exactly the vertices reachable in at most
`k` transmissions. The source establishes the base case. Any new mark comes
from one edge after a route of at most `k-1` edges. Conversely, split any route
of at most `k` edges at its final edge and its predecessor was already marked.
The first round that reaches the target is therefore the minimum. If a round
makes no progress the marked set is closed under forwarding. Any reachable
target also has a simple route of at most `V-1` edges because cycles can be
removed.

For breadth-first search, queued distances are nondecreasing. Expanding distance
`d` can only append distance `d+1`. If a newly marked relay already had a
shorter route, the predecessor on that shorter route would have been dequeued
before the current relay and marked it sooner. Each relay enters the queue at
most once, so the search terminates after at most `V` dequeues. Exhausting the
queue leaves no unprocessed reachable relay that could extend a route.

## Complexity

Let `V` be the number of relays and `E` the total number of adjacency entries,
including repeated edges. Array indexing and operations on vertex indices use a
machine-word model. Both solvers perform a full `O(V+E)` validation pass.

The baseline can scan `V` rows and `E` entries and copy `V` marks in each
of `V-1` rounds, giving `O(V(V+E))` worst-case time. The previous and next
mark arrays use `O(V)` auxiliary space. Early arrival or a stable frontier
can cut the number of rounds.

Breadth-first search inspects each reachable vertex and its edges at most once.
Including validation, the time bound is `O(V+E)`. The queue and distance
array use `O(V)` auxiliary space even when all relays are reachable. There is
no recursive stack. The scalar output uses constant space.

## Verification

Run `python -B -m unittest discover -s tests -p test_signal_hops.py`.
The tests cover directed links, disconnected cyclic regions, repeated edges,
early arrival via a shortcut, a graph with one vertex, malformed input, and a
1,500-relay iterative traversal. Three hundred trials from seed `4601` compare
the queue against the round-based reference on small graphs. The verification
workflow runs the same suite as part of the repository checks.

[Implementations](../casebook/solutions/signal_hops.py) ·
[Tests](../tests/test_signal_hops.py) · [Verification workflow](../docs/TESTING.md)

## Interview practice

**Short answer.** Expand shortest routes first. A FIFO queue groups expansions
by their distance from the source, so a relay's first discovery fixes its
minimum.

**Technical explanation.** Start with the one-relay frontier at distance zero.
Everyone newly discovered from that frontier is one hop away. Carry that
argument to each later frontier. Demonstrate on a graph with a direct route and
a longer chain to the same target, placing the long chain first in the source
row to show why adjacency order does not determine the answer.

**Pitfalls and follow-ups.** Explain how marking on dequeue could introduce
duplicates. Describe the added predecessor array needed to recover an actual
route. Discuss what breaks if transmissions have unequal cost.

**Worksheet.** Draw a frontier trace for a cyclic graph with an unreachable
target. Then deliberately make the baseline read from the list it is writing
to. Write a three-relay chain that exposes the wrong hop count and explain how
to repair the pass.
