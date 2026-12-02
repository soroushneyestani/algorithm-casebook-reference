"""Minimum signed charge cost of crossing a linear survey route."""

Costs = list[int] | tuple[int, ...]
MAX_CHECKPOINTS = 100_000
MIN_COST = -(2**31)
MAX_COST = 2**31 - 1


def _validate(costs: Costs) -> None:
    if not isinstance(costs, (list, tuple)) or len(costs) > MAX_CHECKPOINTS:
        raise ValueError("route must be a list or tuple of at most 100,000 costs")
    for cost in costs:
        if type(cost) is not int or not MIN_COST <= cost <= MAX_COST:
            raise ValueError("checkpoint costs must be signed 32-bit integers")


def baseline(costs: Costs) -> int:
    """Tabulate the optimum cost for each visited coordinate."""
    _validate(costs)
    if not costs:
        return 0
    best = [0, costs[0]]
    for index in range(1, len(costs)):
        best.append(costs[index] + min(best[-1], best[-2]))
    return min(best[-1], best[-2])


def optimized(costs: Costs) -> int:
    """Keep only the two predecessor costs needed by the next step."""
    _validate(costs)
    if not costs:
        return 0
    two_back, previous = 0, costs[0]
    for index in range(1, len(costs)):
        two_back, previous = previous, costs[index] + min(previous, two_back)
    return min(previous, two_back)
