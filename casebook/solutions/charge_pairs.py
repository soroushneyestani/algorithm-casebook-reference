"""Count qualifying pairs of calibration offsets in sorted order."""

type Offsets = list[int] | tuple[int, ...]

_LIMIT = 100_000
_INT32_MIN = -(1 << 31)
_INT32_MAX = (1 << 31) - 1
_INT64_MIN = -(1 << 63)
_INT64_MAX = (1 << 63) - 1


def _validate(offsets: Offsets, low: int, high: int) -> None:
    if type(offsets) not in (list, tuple):
        raise TypeError("offsets must be a list or tuple")
    if type(low) is not int or type(high) is not int:
        raise TypeError("bounds must be integers")
    if not _INT64_MIN <= low <= high <= _INT64_MAX:
        raise ValueError("bounds must be ordered signed 64-bit integers")
    if len(offsets) > _LIMIT:
        raise ValueError("at most 100,000 offsets are allowed")

    previous = _INT32_MIN
    for offset in offsets:
        if type(offset) is not int:
            raise TypeError("offsets must be integers")
        if not previous <= offset <= _INT32_MAX:
            raise ValueError("offsets must be sorted signed 32-bit integers")
        previous = offset


def baseline(offsets: Offsets, low: int, high: int) -> int:
    """Check every pair of distinct indices against the closed interval."""
    _validate(offsets, low, high)
    count = 0
    for left, offset in enumerate(offsets):
        for right in range(left + 1, len(offsets)):
            if low <= offset + offsets[right] <= high:
                count += 1
    return count


def _count_at_most(offsets: Offsets, bound: int) -> int:
    left = 0
    right = len(offsets) - 1
    count = 0
    while left < right:
        if offsets[left] + offsets[right] <= bound:
            count += right - left
            left += 1
        else:
            right -= 1
    return count


def optimized(offsets: Offsets, low: int, high: int) -> int:
    """Subtract the count below the interval from the count at its upper bound."""
    _validate(offsets, low, high)
    return _count_at_most(offsets, high) - _count_at_most(offsets, low - 1)
