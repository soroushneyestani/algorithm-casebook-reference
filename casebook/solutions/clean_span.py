"""Find the earliest longest capture window within a flag allowance."""

type Readings = list[bool] | tuple[bool, ...]

_LIMIT = 100_000


def _validate(flagged: Readings, allowance: int) -> None:
    if type(flagged) not in (list, tuple):
        raise TypeError("flagged readings must be a list or tuple")
    if type(allowance) is not int:
        raise TypeError("allowance must be an integer")
    if len(flagged) > _LIMIT or not 0 <= allowance <= _LIMIT:
        raise ValueError("at most 100,000 readings and an allowance from 0 to 100,000 are allowed")
    if any(type(reading) is not bool for reading in flagged):
        raise TypeError("each reading must be a boolean")


def baseline(flagged: Readings, allowance: int) -> tuple[int, int]:
    """Grow a fresh window from every possible start index."""
    _validate(flagged, allowance)
    best_start = best_length = 0
    for start in range(len(flagged)):
        flag_count = 0
        for end in range(start, len(flagged)):
            flag_count += flagged[end]
            if flag_count > allowance:
                break
            length = end - start + 1
            if length > best_length:
                best_start, best_length = start, length
    return best_start, best_start + best_length


def optimized(flagged: Readings, allowance: int) -> tuple[int, int]:
    """Retain the longest valid suffix at each visited end index."""
    _validate(flagged, allowance)
    start = flag_count = best_start = best_length = 0
    for end, reading in enumerate(flagged):
        flag_count += reading
        while flag_count > allowance:
            flag_count -= flagged[start]
            start += 1
        length = end - start + 1
        if length > best_length:
            best_start, best_length = start, length
    return best_start, best_start + best_length
