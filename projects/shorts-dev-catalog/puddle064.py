"""Controlled teaching model. No measurements of a particular game or device."""
from dataclasses import dataclass
from math import ceil, exp, hypot, isfinite, pi, sin

@dataclass(frozen=True)
class Pipeline:
    device: str
    driver: str
    variant: str
    render_state: str

    def __post_init__(self):
        if not all(k.strip() for k in (self.device, self.driver, self.variant, self.render_state)):
            raise ValueError("incomplete pipeline")

@dataclass(frozen=True)
class Budget:
    preparation_ms: float
    frame_ms: float
    period_ms: float
    missed: int


def budget(pipeline, ready, draw_ms=10., setup_ms=18., hz=60):
    """Serial example. Use a frozen set to avoid changing one run during another."""
    if not all(isfinite(v) and v > 0 for v in (draw_ms, setup_ms, hz)):
        raise ValueError('expect positive times and rate')
    period = 1000/hz
    prep = 0. if pipeline in ready else setup_ms
    work = draw_ms+prep
    return Budget(prep,work,period,ceil(work/period)-1)


def compare():
    a = Pipeline('A','one','ripples','water')
    b = Pipeline('B','one','ripples','water')
    upgrade = Pipeline('A','two','ripples','water')
    ready = frozenset([a])
    return {
        'first_use':budget(a,()),
        'preloaded':budget(a,ready),
        'repeat':budget(a,ready),
        'other_card':budget(b,ready),
        'after_invalidation':budget(upgrade,ready),
        'prebuilt_for_new_driver':budget(upgrade,(upgrade,)),
    }


def height(x, z, elapsed):
    """Moving damped ring on the example pond, elapsed in seconds, lengths in metres."""
    if elapsed <= 0:
        return 0.
    r = hypot(x,z)
    offset = r-1.2*elapsed
    falloff = exp(-18*offset*offset-1.35*elapsed)
    return .055 * sin(2*pi * offset/.31)*min(1.,elapsed*20)*falloff


def frame_state(tick, stall, contact=60):
    """At 60 Hz, freeze the last shown picture for each missed deadline.
    Count simulation steps here, assuming the example pauses its simulation too.
    """
    if not all(type(k) is int and k>=0 for k in (tick,stall,contact)) or contact == 0:
        raise ValueError('invalid frame data')
    visible = tick - min(stall, max(0,tick-contact+1))
    t = (visible-contact)/60
    falling = t < 0
    ball_y = max(0., 4.905*(1-(1+min(0.,max(-1.,t)))**2))
    return dict(request=tick,visible=visible,waiting=contact<=tick<contact+stall,
                seconds=t,dropletY=ball_y,falling=falling,radius=max(0.,1.2*t))
