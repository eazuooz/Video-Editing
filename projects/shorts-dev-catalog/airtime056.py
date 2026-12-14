"""Vertical jump teaching models, in metres and seconds. Independent of game constants."""
from dataclasses import dataclass
from fractions import Fraction as Q


@dataclass(frozen=True)
class State:
    t: Q
    height: Q
    speed: Q


@dataclass(frozen=True)
class Segment:
    duration: Q
    gravity: Q

    def advance(self, start, dt):
        if dt < 0 or dt > self.duration:
            raise ValueError("Time outside segment")
        return State(start.t + dt,
                     start.height + start.speed * dt - self.gravity * dt**2 / 2,
                     start.speed - self.gravity * dt)


# Height is positive up. The held-rise and peak assist are isolated experiments.
UP = Segment(Q(1, 2), Q(8))
DOWN = Segment(Q(1, 2), Q(8))
QUARTER = Segment(Q(1, 4), Q(8))
LIGHT = Segment(Q(1, 2), Q(4))
PATHS = {
    "uniform": (UP, DOWN),
    "quick_drop": (UP, Segment(Q(1, 4), Q(32))),
    "sustain": (Segment(Q(11, 100), Q(0)), UP, Segment(Q(3, 5), Q(8))),
    "peak_assist": (QUARTER, LIGHT, LIGHT, QUARTER),
}


def duration(mode):
    return sum(s.duration for s in PATHS[mode])


def state_at(mode, time):
    if time < 0:
        raise ValueError("Negative time")
    point = State(Q(0), Q(0), Q(4))
    for segment in PATHS[mode]:
        point = segment.advance(point, min(segment.duration, Q(time) - point.t))
        if point.t == time:
            return point
    if point.height != 0:
        raise ValueError("Broken ground contact")
    return State(Q(time), Q(0), Q(0))


def peak(mode):
    t = Q(0)
    for segment in PATHS[mode]:
        t += segment.duration
        sample = state_at(mode, t)
        if not sample.speed:
            return sample
    raise ValueError("No apex")


def correction(mode, time):
    """At the apex a one-metre-per-second input begins. Stop horizontal movement at contact."""
    if mode not in ("uniform", "peak_assist") or time < 0:
        raise ValueError("Not a landing adjustment trial")
    return max(Q(0), min(Q(time), duration(mode)) - peak(mode).t)


def on_target(offset):
    # Judge the marker under the foot, independently of the mesh width.
    return Q(3, 5) <= offset <= Q(4, 5)


def integration(hz):
    """Semi-implicit Euler during the first half-second only. Do not round between steps."""
    if type(hz) is not int or hz < 2 or hz % 2:
        raise ValueError("Use a positive even number of updates per second")
    dt = Q(1, hz)
    rows = [state_at("uniform", 0)]
    for i in range(hz // 2):
        last = rows[-1]
        speed = last.speed - 8 * dt
        rows.append(State((i + 1) * dt, last.height + speed * dt, speed))
    return rows


def report():
    cases = {}
    for mode in PATHS:
        top = peak(mode)
        end = duration(mode)
        cases[mode] = dict(rise=str(top.t), height=str(top.height),
                           drop=str(end - top.t), contact=str(end))
    aim = {}
    for mode in ("uniform", "peak_assist"):
        offset = correction(mode, duration(mode))
        aim[mode] = dict(offset=str(offset), inside=on_target(offset))
    return dict(paths=cases, marker=aim, heightAtHalfSecond={
        str(hz): str(integration(hz)[-1].height) for hz in (4, 8, 60)
    })
