"""Minimum hop count through a directed network of relays."""

from collections import deque

Adjacency = list[list[int] | tuple[int, ...]] | tuple[list[int] | tuple[int, ...], ...]


def _validate(adjacency: Adjacency, source: int, target: int) -> None:
    if not isinstance(adjacency, (list, tuple)) or not adjacency:
        raise ValueError("the relay network must be a nonempty list or tuple")
    size = len(adjacency)
    if type(source) is not int or not 0 <= source < size:
        raise ValueError("source is outside the relay network")
    if type(target) is not int or not 0 <= target < size:
        raise ValueError("target is outside the relay network")
    for outgoing in adjacency:
        if not isinstance(outgoing, (list, tuple)):
            raise ValueError("outgoing destinations must be a list or tuple")
        for destination in outgoing:
            if type(destination) is not int or not 0 <= destination < size:
                raise ValueError("an outgoing destination is outside the relay network")


def baseline(adjacency: Adjacency, source: int, target: int) -> int | None:
    """Propagate reachability in rounds that each scan the whole graph."""
    _validate(adjacency, source, target)
    if source == target:
        return 0
    reached = [False] * len(adjacency)
    reached[source] = True
    for hops in range(1, len(adjacency)):
        next_reached = reached.copy()
        changed = False
        for relay, outgoing in enumerate(adjacency):
            if reached[relay]:
                for destination in outgoing:
                    if not next_reached[destination]:
                        next_reached[destination] = True
                        changed = True
        if next_reached[target]:
            return hops
        if not changed:
            break
        reached = next_reached
    return None


def optimized(adjacency: Adjacency, source: int, target: int) -> int | None:
    """Use a FIFO queue to expand each reachable relay at most once."""
    _validate(adjacency, source, target)
    distance = [-1] * len(adjacency)
    distance[source] = 0
    pending = deque([source])
    while pending:
        relay = pending.popleft()
        if relay == target:
            return distance[relay]
        for destination in adjacency[relay]:
            if distance[destination] == -1:
                distance[destination] = distance[relay] + 1
                pending.append(destination)
    return None
