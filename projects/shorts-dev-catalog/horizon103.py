"""A cross-section through a fictional planet. Units are km and radians.

Density columns are relative to a kilometre of gas at surface density.
They illustrate how a ray samples the shell, not a game's brightness curve.
"""
from dataclasses import dataclass
from math import acos, cos, sin, sqrt, tan, exp, isfinite, ulp


@dataclass(frozen=True)
class Atmosphere:
    radius: float = 600.
    thickness: float = 70.
    scale: float = 8.

    def __post_init__(self):
        if not all(isfinite(v) and v > 0 for v in (self.radius, self.thickness, self.scale)):
            raise ValueError('Positive finite distances only')

    def observer(self, height):
        if not isfinite(height) or height <= 0:
            raise ValueError('The camera must be above the surface')
        return self.radius + height

    def dip(self, height):
        return acos(self.radius / self.observer(height))

    def horizon(self, height, x, horizontal_fov, aspect=2.):
        """NDC y (up positive) for a level camera, using a separate tangent at each x."""
        if not (-1 <= x <= 1 and 0 < horizontal_fov < 2*acos(0.) and isfinite(aspect) and aspect>0):
            raise ValueError('Invalid viewport')
        w = tan(.5*horizontal_fov)
        y = -sqrt(1+(x*w)**2) * tan(self.dip(height)) * aspect/w
        return max(-1.,y) if y >= -1-8*ulp(1.) else None

    def segment(self, height, elevation):
        """First visible [near,far] gas interval and which surface ends it."""
        r = self.observer(height)
        if not isfinite(elevation) or abs(elevation) > acos(0.):
            raise ValueError('Elevation outside vertical section')
        if height >= self.thickness and elevation >= 0:
            return None
        closest = -r*sin(elevation)
        b = r*cos(elevation)
        outer = self.radius+self.thickness
        # A projected tangent can round to either side of the limb.
        tolerance = 8 * ulp(r)
        if abs(b-self.radius) <= tolerance:
            b = self.radius
        if b >= outer-tolerance:
            return None
        half = sqrt((outer-b)*(outer+b))
        lo, hi = max(closest-half,0.), closest+half
        if hi <= lo:
            return None
        hit = closest > 0 and b < self.radius
        if hit:
            hi = closest-sqrt((self.radius-b)*(self.radius+b))
        return lo, hi, hit

    def column(self, height, elevation, steps=32):
        """Midpoint ray march. Keep sample positions for matching the diagram to the pixel."""
        if type(steps) is not int or not 1 <= steps <= 8192:
            raise ValueError('Invalid number of samples')
        span = self.segment(height,elevation)
        if span is None:
            return [],0.
        a,b,_ = span
        ds = (b-a)/steps
        r = self.observer(height)
        points = []
        total = 0.
        for i in range(steps):
            distance = a + (i+.5)*ds
            z = distance*cos(elevation)
            y = r+distance*sin(elevation)
            h = sqrt(y*y+z*z)-self.radius
            total += ds*exp(-h/self.scale)
            points.append((distance,h,total))
        return points,total
