"""Maximum number of non-overlapping calibration audit slots."""

Slot = tuple[int, int] | list[int]
Slots = list[Slot] | tuple[Slot, ...]
MIN_ENDPOINT = -(2**31)
MAX_ENDPOINT = 2**31 - 1


def _validate(intervals: Slots) -> None:
    if not isinstance(intervals, (list, tuple)):
        raise ValueError("slots must be a list or tuple")
    for interval in intervals:
        if not isinstance(interval, (list, tuple)) or len(interval) != 2:
            raise ValueError("each slot must contain exactly a start and an end")
        start, end = interval
        if type(start) is not int or type(end) is not int:
            raise ValueError("endpoints must be integers")
        if not MIN_ENDPOINT <= start < end <= MAX_ENDPOINT:
            raise ValueError("require signed 32-bit endpoints and start < end")


def baseline(intervals: Slots) -> int:
    """Find the best chain ending at each slot by checking earlier starts."""
    _validate(intervals)
    by_start = sorted(intervals, key=lambda slot: slot[0])
    best_ending = [1] * len(by_start)
    for index, (start, _) in enumerate(by_start):
        for previous in range(index):
            if by_start[previous][1] <= start:
                best_ending[index] = max(best_ending[index], best_ending[previous] + 1)
    return max(best_ending, default=0)


def optimized(intervals: Slots) -> int:
    """Greedily take the compatible slot that finishes earliest."""
    _validate(intervals)
    count = 0
    finished_at = None
    for start, end in sorted(intervals, key=lambda slot: slot[1]):
        if finished_at is None or start >= finished_at:
            count += 1
            finished_at = end
    return count
