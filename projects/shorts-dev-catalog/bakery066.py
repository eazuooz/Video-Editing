"""Camera looks along +Z. The bakery uses a vertical wall and parallel light."""
from dataclasses import dataclass
from math import isfinite, radians, tan

EYE = 1.56
WALL = 2.0
LIGHT = (-.41, -.18, 1.)
FOV = 70.


def wall_point(p):
    x, y, z = p
    if not all(map(isfinite,p)) or z >= WALL:
        raise ValueError("the caster must be in front of the wall")
    travel = (WALL-z)/LIGHT[2]
    return x+LIGHT[0]*travel, y+LIGHT[1]*travel, WALL


def screen(p, angle=FOV):
    x, y, z = p
    if not (0 < angle < 180 and z > 0 and all(map(isfinite,p))):
        raise ValueError("point behind camera or invalid field of view")
    span = 2*z*tan(radians(angle*.5))
    return .5+x/span, .5+(y-EYE)/span


def bun(t):
    if not 0 <= t <= 1:
        raise ValueError("lift must be a fraction")
    lift = t*t*(3-2*t)
    return .165, 1.375+.225*lift, .565


@dataclass(frozen=True)
class Frame:
    hand: tuple
    customer: tuple
    on_wall: tuple
    width: float


def observe(visible, external, arm_angle=FOV):
    # Only the external model casts onto the wall. The customer faces the baker.
    near, far = bun(visible), bun(external)
    customer = screen((-far[0], far[1], 1.8-far[2]))
    x,y,z = near
    width = screen((x+.085,y,z),arm_angle)[0]-screen((x-.085,y,z),arm_angle)[0]
    return Frame(screen(near,arm_angle),customer,screen(wall_point(far)),width)
