"""A robot claps on a clock with 48,000 samples per second. No device latency model."""
from dataclasses import dataclass
from fractions import Fraction

RATE=48000
FILM=60
PER_FRAME=RATE//FILM
INTERVAL=RATE*60//120
MOTION=RATE//2

@dataclass(frozen=True)
class Clap:
    pressed:int
    target:int
    skipped:bool

    @property
    def span(self):
        return self.target-self.pressed

    @property
    def multiplier(self):
        return Fraction(MOTION,self.span)

    def position(self,now):
        elapsed=max(0,min(now-self.pressed,self.span))
        return Fraction(elapsed,self.span)


def plan(pressed,allow_skip=True):
    """Use a strictly later beat. Exactly half a beat is enough to keep it."""
    if type(pressed) is not int or pressed<0:
        raise ValueError("Expected a non-negative song sample")
    target=(pressed//INTERVAL+1)*INTERVAL
    short=allow_skip and 2*(target-pressed)<INTERVAL
    return Clap(pressed,target+INTERVAL if short else target,short)


def from_frame(frame,allow_skip=True):
    return plan(frame*PER_FRAME,allow_skip)
