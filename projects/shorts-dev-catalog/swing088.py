"""Door lab in metres. The hinge is the Y axis. Positive travel is toward +Z."""
from dataclasses import dataclass
from math import cos, sin, hypot, exp, asin, atan2, isfinite, radians

# Scale the 002 interior door to 1.2 m at its outside edge.
WIDTH = 1.2
SCALE = WIDTH / 1.493
HEIGHT = 2 * 1.265757 * SCALE
HALF = .097 * SCALE
RADIUS = .22
LIMIT = radians(95)


def knob(angle, side=1):
    """Centre of the selected knob, from the two sets of FBX vertices."""
    if side not in (-1, 1) or not isfinite(angle):
        raise ValueError("Invalid approach")
    x, y = (1.398647, -.003146) if side == 1 else (1.396894, -.003397)
    z = -.173496 * side
    c, s = cos(angle), sin(angle)
    return SCALE*(x*c - z*s), HEIGHT/2 + SCALE*y, SCALE*(z*c + x*s)


def clearance(x, z, angle):
    """Signed clearance between the round torso and a rectangular moving slab."""
    c, s = cos(angle), sin(angle)
    along = x*c + z*s
    dx = abs(along-WIDTH/2) - WIDTH/2
    dz = abs(z*c - x*s) - HALF
    return hypot(max(0, dx), max(0, dz)) + min(0, max(dx, dz)) - RADIUS


def open_away(side, progress):
    if side not in (-1, 1) or not 0 <= progress <= 1:
        raise ValueError("Approach needs a known side and a valid phase")
    return side * radians(90) * progress**2 * (3-2*progress)


@dataclass(frozen=True)
class Sample:
    z: float
    speed: float
    angle: float
    omega: float
    impulse: float
    arm: float
    gap: float


def push(x=.76, speed=1.25, mass=18., drag=1.15, seconds=3, steps=8):
    """A constrained walker pushes an initially closed leaf. No button, motor or hand target.

    Torso traverses a straight track, is free along Z, and is driven by bounded
    acceleration. A frictionless inelastic contact impulse couples that axis
    to the door's angular velocity. Normal points from walker to panel.
    """
    if not HALF+RADIUS < x < WIDTH-RADIUS or not 0 < speed <= 3 or not 1 <= mass <= 100:
        raise ValueError("Outside test range")
    if not 0 <= drag <= 10 or type(steps) is not int or not 4 <= steps <= 64:
        raise ValueError("Bad damping or time step")
    if type(seconds) is not int or not 1 <= seconds <= 10:
        raise ValueError('Bad duration')
    body = 68.
    inertia = mass*(WIDTH**2 + HALF**2)/3
    dt = 1/(60*steps)
    z, velocity = -.75, speed
    angle = spin = 0.
    for frame in range(60*seconds+1):
        force_dt = radius = 0.
        for _ in range(steps if frame else 0):
            velocity = min(speed, velocity + 3*dt)
            spin *= exp(-drag*dt)
            c, s = cos(angle), sin(angle)
            r = x*c + z*s
            gap = x*s - z*c - HALF - RADIUS
            closing = velocity*c - spin*r
            if 0 < r < WIDTH and closing > 0 and gap <= closing*dt:
                impulse = closing / (c*c/body + r*r/inertia)
                velocity -= impulse*c/body
                spin += impulse*r/inertia
                force_dt += impulse
                radius = r
            z += velocity*dt
            angle += spin*dt
            # At contact the tangent line to the torso has signed distance
            # radius plus half the slab thickness. Clear substep drift.
            if clearance(x,z,angle) < 0 and x > HALF+RADIUS:
                angle = max(angle, atan2(z,x) + asin((HALF+RADIUS)/hypot(x,z)))
            if angle >= LIMIT:
                angle, spin = LIMIT, 0.
        yield Sample(z, velocity, angle, spin, force_dt, radius, clearance(x, z, angle))
