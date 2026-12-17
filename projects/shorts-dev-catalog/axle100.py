"""Four local height probes on a small-angle, three-degree-of-freedom mail van.
SI throughout. A measuring model for the Unity demonstration only.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Van:
    mass: float = 1200.0
    half_width: float = .78
    half_length: float = 1.30
    spring: float = 24000.
    damping: float = 2500.
    travel: float = .36
    gravity: float = 9.81
    roll_inertia: float = 660.
    pitch_inertia: float = 1650.

    @property
    def sag(self):
        return self.mass * self.gravity / (4 * self.spring)

    @property
    def corners(self):
        return [(x*self.half_width, z*self.half_length)
                for z in (1,-1) for x in (-1,1)]


@dataclass(frozen=True)
class Motion:
    lift: float = 0.
    bank: float = 0.   # Positive raises the right side
    pitch: float = 0.  # Positive raises the front
    up: float = 0.
    roll_speed: float = 0.
    pitch_speed: float = 0.


def loads(v, state, road):
    """Apply force to the sprung mass only. Ignore unsprung mass and tire compliance."""
    forces = []
    for (x,z),height in zip(v.corners,road,strict=True):
        rise = state.lift + x*state.bank + z*state.pitch
        speed = state.up + x*state.roll_speed + z*state.pitch_speed
        compression = v.sag + height - rise
        if compression > v.travel:
            raise ValueError('Outside range of linear spring comparison')
        # Damping resists body velocity. No impulse from differentiating a stepped input.
        force = 0 if compression <= 0 else max(0.,v.spring*compression - v.damping*speed)
        forces.append((max(0.,compression),force))
    return forces


def advance(v, state, road, dt=1/240):
    if not 0 < dt <= 1/120:
        raise ValueError('Use fixed small timesteps')
    forces = [f for _,f in loads(v,state,road)]
    roll = sum(f*x for f,(x,z) in zip(forces,v.corners,strict=True))
    pitch = sum(f*z for f,(x,z) in zip(forces,v.corners,strict=True))
    up = state.up + dt*(sum(forces)/v.mass-v.gravity)
    w = state.roll_speed + dt*roll/v.roll_inertia
    p = state.pitch_speed + dt*pitch/v.pitch_inertia
    return Motion(state.lift+dt*up, state.bank+dt*w, state.pitch+dt*p, up, w, p)


def sample(right=True, damped=True, seconds=3):
    v = Van(damping=2500. if damped else 0.)
    state = Motion()
    for i in range(seconds*240+1):
        t=i/240
        # Fixed speed 2 m/s. A 40 cm long, 8 cm high step passes under one side.
        # 48 steps for 40 cm, 312 steps between axles. Keep [start,end) exact.
        road = [.08 if 0 <= i-60-(0 if z>0 else 312) < 48 and (x>0 or not right) else 0.
                for x,z in v.corners]
        if i%4==0:
            yield t, road, state, loads(v,state,road)
        state = advance(v,state,road)
