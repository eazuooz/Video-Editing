"""Episode 114's shell-switch puzzle, in game squares and logical steps.

Down is positive. Only the pearl's centre counts. The switch occupies a thin
interval on its vertical path. A separate display clock may lag the game clock.
There is no engine, asset or wall-time dependency.
"""
from dataclasses import dataclass
from math import floor, isfinite


START = -1.
AIR = 4.
TARGET = 1.
SWITCH = (2., 2.1)
RANGE = 3.


@dataclass(frozen=True)
class Adjustment:
    gap: float
    gain: float
    applied_gain: float
    correction: float
    speed: float
    overshoot: bool


def adjust(current, target, gain, *, bounded=True):
    """D3. One speed update. Gain scales the remaining signed difference."""
    if not all(map(isfinite, (current, target, gain))) or gain < 0:
        raise ValueError('Expected finite speeds and a nonnegative gain')
    applied = min(gain, 1.) if bounded else gain
    gap = target-current
    correction = applied*gap
    speed = target if applied == 1. else current+correction
    if not all(map(isfinite, (gap, correction, speed))):
        raise ValueError('Speed update outside the numeric range')
    crossed = speed < target < current or current < target < speed
    return Adjustment(gap, gain, applied, correction, speed, crossed)


# D2 compares AIR and WATER over one full step. D3 shows why the gain is capped.
WATER = adjust(AIR, TARGET, 2.).speed
ENTRY = -START/AIR


@dataclass(frozen=True)
class Move:
    start: float
    end: float
    depth: float
    speed: float
    proposed: float   # dashed tip before the range and switch checks
    checked: float    # tip after the range cap, before the switch check
    stop: float       # actual centre at end


@dataclass(frozen=True)
class View:
    time: float
    picture_time: float
    centre: float
    picture: float
    remaining: float
    splashes: int
    score: int


@dataclass(frozen=True)
class Run:
    limit: float
    moves: tuple[Move, ...]
    entry: float
    contact: float | None

    def depth(self, time):
        """Seek along each piece, including the air part of the first step."""
        if not isfinite(time) or time < 0:
            raise ValueError('Expected a finite, nonnegative game time')
        for move in self.moves:
            if time < move.end:
                return move.depth + move.speed*(time-move.start)
        return self.moves[-1].stop

    def sample(self, time, delay=0.):
        """D1, D10 and D11. Counts are cumulative, independent of draw order."""
        if not isfinite(delay) or delay < 0:
            raise ValueError('Expected a finite, nonnegative display delay')
        centre = self.depth(time)
        picture_time = max(0., time-delay)
        return View(time, picture_time, centre, self.depth(picture_time),
                    self.limit-max(0., centre), int(time >= self.entry),
                    int(self.contact is not None and time >= self.contact))


def run(limit=RANGE, *, split=True, endpoints=False):
    """Build a complete run without drawing it.

    D4 uses split=False to retain the *wrong* air speed for the remainder
    of step one. D5 splits correctly. D6 tests only the proposed endpoints
    after range clipping. D7 checks the whole segment. D8 and D9 use limits
    of one and zero squares, respectively. Contact at the cap is included.
    """
    if not isfinite(limit) or not 0. <= limit <= RANGE:
        raise ValueError('Underwater range must fit the three-square tank')
    moves = [Move(0., ENTRY, START, AIR, 0., 0., 0.)]
    time = ENTRY
    depth = 0.
    contact = None
    while depth < limit:
        speed = WATER if split or time >= 1. else AIR
        next_step = floor(time)+1
        proposed = depth+speed*(next_step-time)
        checked = min(proposed, limit)
        stop = checked
        if endpoints:
            hit = SWITCH[0] <= checked <= SWITCH[1]
        else:
            hit = depth <= SWITCH[0] <= checked
            if hit:
                stop = SWITCH[0]
        end = time+(stop-depth)/speed
        moves.append(Move(time, end, depth, speed, proposed, checked, stop))
        if hit:
            contact = end
            break
        time, depth = end, stop
    return Run(limit, tuple(moves), ENTRY, contact)
