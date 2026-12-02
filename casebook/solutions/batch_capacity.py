"""Minimize the peak load of contiguous nonempty archive batches."""

type Sizes = list[int] | tuple[int, ...]

_LIMIT = 100_000
_MAX_SIZE = (1 << 31) - 1


def _validate(sizes: Sizes, max_batches: int) -> None:
    if type(sizes) not in (list, tuple):
        raise TypeError("sizes must be a list or tuple")
    if type(max_batches) is not int:
        raise TypeError("max_batches must be an integer")
    if len(sizes) > _LIMIT or not 1 <= max_batches <= _LIMIT:
        raise ValueError("at most 100,000 sizes and 1 to 100,000 batches are allowed")
    for size in sizes:
        if type(size) is not int:
            raise TypeError("each size must be an integer")
        if not 1 <= size <= _MAX_SIZE:
            raise ValueError("sizes must be positive signed 32-bit integers")


def baseline(sizes: Sizes, max_batches: int) -> int:
    """Use dynamic programming over each possible final cut."""
    _validate(sizes, max_batches)
    if not sizes:
        return 0

    prefix = [0]
    for size in sizes:
        prefix.append(prefix[-1] + size)
    previous = prefix
    unreachable = prefix[-1] + 1
    for group_count in range(2, min(max_batches, len(sizes)) + 1):
        current = [unreachable] * len(prefix)
        for end in range(group_count, len(prefix)):
            best = unreachable
            for cut in range(group_count - 1, end):
                last_load = prefix[end] - prefix[cut]
                best = min(best, max(previous[cut], last_load))
            current[end] = best
        previous = current
    return previous[-1]


def _fits(sizes: Sizes, max_batches: int, capacity: int) -> bool:
    batches = 1
    load = 0
    for size in sizes:
        if load + size > capacity:
            batches += 1
            if batches > max_batches:
                return False
            load = 0
        load += size
    return True


def optimized(sizes: Sizes, max_batches: int) -> int:
    """Binary-search an integer capacity with a greedy feasibility check."""
    _validate(sizes, max_batches)
    if not sizes:
        return 0

    low, high = max(sizes), sum(sizes)
    while low < high:
        middle = (low + high) // 2
        if _fits(sizes, max_batches, middle):
            high = middle
        else:
            low = middle + 1
    return low
