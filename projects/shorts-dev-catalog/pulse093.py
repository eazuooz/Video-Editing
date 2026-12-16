"""093. A small timing experiment for a lit marimba, independent of the source game."""
from dataclasses import dataclass

BEAT = 150
STEP = 100
PAD_MS = 15
SPEED = 20  # millimetres of travel per millisecond on the stage

def previous_crossing(a, b, moment=BEAT):
    """Include the newly reached endpoint only. Adjacent spans never play a note twice."""
    if b < a:
        raise ValueError('Clock went backwards')
    return a < moment <= b


def hits(times):
    return [i for i in range(1, len(times)) if previous_crossing(times[i-1], times[i])]


def x_mm(ms, rate=SPEED):
    return (ms - BEAT) * rate


def sparks(now, duration, rate=SPEED):
    """Visible ribbon from recent positions. It has no input to the scoring clock."""
    if duration < 0 or now < 0:
        raise ValueError('Negative duration')
    first = max(0, now-duration)
    return [x_mm(t, rate) for t in range(first, now, 5)] + [x_mm(now, rate)]


@dataclass(frozen=True)
class KeyPress:
    clock: int
    correction: int = 0
    tolerance: int = 40

    def __post_init__(self):
        if self.tolerance < 0:
            raise ValueError('Invalid window')

    @property
    def common(self):
        return self.clock + self.correction

    @property
    def offset(self):
        return self.common - BEAT

    @property
    def accepted(self):
        return abs(self.offset) <= self.tolerance


def study():
    stamps = list(range(0, 401, STEP))
    return dict(stamps=stamps, locations=[x_mm(t) for t in stamps],
                sampled=[t for t in stamps if abs(t-BEAT)<=PAD_MS],
                crossed=hits(stamps), windows=[dict(press=t.clock,
                    offset=t.offset,corrected=t.common,limit=t.tolerance,score=int(t.accepted))
                    for t in (KeyPress(180,0,20), KeyPress(180), KeyPress(180,30), KeyPress(150,30))],
                at250={str(d):sparks(250,d)for d in (40,200)})

if __name__=='__main__':
    print(study())
