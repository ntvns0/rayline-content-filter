
from typing import List, Tuple


def merge_ranges(hit_times: List[float], pad: float, merge_gap: float) -> List[Tuple[float, float]]:
    if not hit_times:
        return []

    hit_times = sorted(hit_times)
    ranges = [(t - pad, t + pad) for t in hit_times]

    merged = [ranges[0]]
    for s, e in ranges[1:]:
        ps, pe = merged[-1]
        if s <= pe + merge_gap:
            merged[-1] = (ps, max(pe, e))
        else:
            merged.append((s, e))
    return merged


def invert_ranges(bad: List[Tuple[float, float]], duration: float) -> List[Tuple[float, float]]:
    if not bad:
        return [(0.0, duration)]

    bad = [(max(0.0, s), min(duration, e)) for s, e in bad if e > 0 and s < duration]
    bad.sort()

    safe: List[Tuple[float, float]] = []
    cur = 0.0
    for s, e in bad:
        if s > cur:
            safe.append((cur, s))
        cur = max(cur, e)

    if cur < duration:
        safe.append((cur, duration))

    return [(s, e) for s, e in safe if (e - s) > 0.15]

