"""A turn budget and a wall clock share one original duel. No engine timing claims."""
from dataclasses import dataclass

COSTS = {"draw": 1, "step": 10, "tap": 4}
RATE = 20


@dataclass(frozen=True)
class Pose:
    tick: int
    draw: int
    cell: int
    progress: int
    taps: int
    pulse: int


def duel(tick, gap=2):
    if type(tick) is not int or tick < 0 or type(gap) is not int or gap < 1:
        raise ValueError("nonnegative tick, positive distance required")
    left = max(0, tick - COSTS["draw"])
    walked, remainder = divmod(left, COSTS["step"])
    active = min(gap, walked)
    impact = max(0, left - gap * COSTS["step"])
    return Pose(tick, int(tick >= COSTS["draw"]), active,
                remainder if active < gap else 0, int(impact >= COSTS["tap"]), tick % RATE)


def at(frame, fps, manual=None):
    if type(frame) is not int or frame < 0 or type(fps) is not int or fps <= 0:
        raise ValueError("frame and fps")
    if manual is None:
        tick = frame * RATE // fps
    else:
        # A completed input spends an entire action budget. No input, no progress.
        tick = sum(COSTS[action] for stamp, action in manual if 0 <= stamp <= frame)
    return duel(tick)


def report():
    manual = [(0, "draw"), (60, "step"), (120, "step"), (180, "tap")]
    pairs = [[f, at(f, 60, manual).tick, at(f, 60).tick] for f in (0, 30, 60, 75, 120, 180)]
    return dict(rate=RATE, costs=COSTS, sameEnd=at(180, 60, manual) == at(75, 60),
                firstHitAt60=next(i for i in range(180) if at(i, 60).taps),
                frameManualAuto=pairs)
