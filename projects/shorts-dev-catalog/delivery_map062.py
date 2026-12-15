"""062, reading a flat delivery map. Coordinates are in tiles, not SNES registers."""
from dataclasses import dataclass
from math import sin, cos, isfinite

HORIZON = .25
FAR = .5
NEAR = 1.


@dataclass(frozen=True)
class Scanline:
    # The first coordinate is the left edge, not the centre of the first pixel.
    left: tuple
    span: tuple

    def at(self, position):
        if not 0 <= position <= 1:
            raise ValueError("outside screen")
        return tuple(x+position*d for x,d in zip(self.left,self.span))

    def centres(self, columns):
        if type(columns) is not int or columns <= 0:
            raise ValueError("bad sample count")
        for i in range(columns):
            yield self.at((i+.5)/columns)


def affine(x,y, *, offset=(0.,0.), scale=(1.,1.), skew=0., angle=0.):
    """Stretch, shear horizontally, rotate in map coordinates, then translate."""
    u,v = scale[0]*x, scale[1]*y
    u += skew*v
    return (offset[0]+u*cos(angle)-v*sin(angle),
            offset[1]+u*sin(angle)+v*cos(angle))


def row(y, *, heading=0., eye=(0.,0.), perspective=True):
    """x increases to the right and z points along the route. y increases down the display."""
    if not HORIZON < y <= 1:
        raise ValueError("sky or off-screen")
    if not all(isfinite(v) for v in (*eye,heading)):
        raise ValueError("non-finite camera")
    # A square display with f = 0.5 screen width, camera height 3 tiles.
    # The flat comparison matches both near and far centres, but has constant magnification.
    depth = 1.5/(y-HORIZON) if perspective else 10-8*y
    width = 2*depth if perspective else 4.
    x,z = eye
    side = (cos(heading),-sin(heading))
    centre = (x+sin(heading)*depth,z+cos(heading)*depth)
    span = tuple(e*width for e in side)
    return Scanline(tuple(c-e*.5 for c,e in zip(centre,span)),span)


def screen(x,z, *, heading=0., eye=(0.,0.)):
    """Independent inverse check for a point on the floor, in display coordinates."""
    dx,dz = x-eye[0],z-eye[1]
    right = dx*cos(heading)-dz*sin(heading)
    depth = dx*sin(heading)+dz*cos(heading)
    if depth<=0:
        raise ValueError("point is not in front")
    return .5+.5*right/depth,HORIZON+1.5/depth
