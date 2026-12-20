"""CPU reference for the fictional planet in trials/103-story-study.json.

The camera faces +Z, +Y is up. Distances are km. All colours are linear RGB
until rgb8(). Unit white solar irradiance, RGB Rayleigh scattering only.
No clouds, multiple scattering, terrain lighting or game-specific assumptions.

Shader order, vector operations per channel
    dC = exp(-h / 8) * dt
    L += phase * BETA * dC * sunlight * exp(-BETA * (C + 0.5 * dC))
    C += dC
    L += exp(-BETA * C) * boundaryRadiance
    display = sRGB(1 - exp(-EXPOSURE * L))
Write display to a linear byte target without an additional sRGB conversion.
"""
from dataclasses import dataclass
from math import asin, atan2, cos, exp, floor, hypot, isfinite, pi, radians, sin, tan, ulp

from horizon103 import Atmosphere

SKY = Atmosphere()
WIDTH, HEIGHT = 1080, 540
HALF_WIDTH = tan(radians(54))
VIEW_STEPS, SUN_STEPS = 32, 8
SUN = (0., .8, .6)  # Towards the source. Sunlight travels in the opposite direction.
SUN_RADIUS = radians(.25)
BETA = (.002, .005, .012)  # Illustrative scattering/extinction per km at the surface.
EXPOSURE = 48.
BLACK = (0., 0., 0.)
Vector = tuple[float, float, float]
RGB = Vector


def _unit(v):
    x, y, z = v
    length = hypot(x, y, z)
    if not isfinite(length) or length == 0:
        raise ValueError('Expected a finite nonzero direction')
    return x / length, y / length, z / length


def panel_ray(x, y):
    """Continuous upper-panel coordinates from top left. Pixel (i,j) uses i+.5,j+.5."""
    if not (0 <= x <= WIDTH and 0 <= y <= HEIGHT):
        raise ValueError('Outside the upper panel')
    return _unit(((2*x-WIDTH)*HALF_WIDTH/WIDTH, (HEIGHT-2*y)*HALF_WIDTH/WIDTH, 1.))


def rgb8(linear):
    """Fixed exposure, exponential tone mapping, sRGB transfer, half-up quantisation."""
    def encode(c):
        if not isfinite(c) or c < 0:
            raise ValueError('Invalid linear radiance')
        u = 1 - exp(-EXPOSURE*c)
        value = 12.92*u if u <= .0031308 else 1.055*u**(1/2.4)-.055
        return floor(255*value+.5)
    r, g, b = linear
    return encode(r), encode(g), encode(b)


def _transmission(column):
    return tuple(exp(-k*column) for k in BETA)


@dataclass(frozen=True)
class Sample:
    distance: float
    height: float
    column: float  # Running camera column through the whole cell.
    sun_column: float | None  # None means the planet blocks sunlight here.
    sunlight: RGB
    camera: RGB  # Transmission to the midpoint.
    added: RGB
    accumulated: RGB


@dataclass(frozen=True)
class Ray:
    direction: Vector
    ground: bool
    sun_disc: bool  # Angular overlap, even if the surface blocks it.
    phase: float
    samples: tuple[Sample, ...]
    column: float
    scattered: RGB

    @property
    def direct_sun(self):
        return self.sun_disc and not self.ground

    def linear(self, surface=None):
        """Incident radiance at the camera. A ground hit requires separately shaded terrain."""
        if self.ground:
            if surface is None:
                raise ValueError('Supply the linear RGB radiance leaving the ground')
            boundary = tuple(surface)
            if len(boundary) != 3 or not all(isfinite(c) and c >= 0 for c in boundary):
                raise ValueError('Invalid ground radiance')
        elif self.direct_sun:
            # A uniform disc with unit irradiance on a plane normal to its centre.
            boundary = (1/(pi*sin(SUN_RADIUS)**2),)*3
        else:
            return self.scattered
        trans = _transmission(self.column)
        return tuple(self.scattered[i] + trans[i]*boundary[i] for i in range(3))


def march(height, direction, sun=SUN):
    """One chosen ray. Each lit midpoint gets its own optical path towards the sun."""
    d = _unit(direction)
    star = _unit(sun)
    r = SKY.observer(height)
    elevation = atan2(d[1], hypot(d[0], d[2]))
    span = SKY.segment(height, elevation)
    points, column = SKY.column(height, elevation, VIEW_STEPS)
    mu = sum(d[i]*star[i] for i in range(3))
    phase = 3*(1 + mu*mu)/(16*pi)
    total, previous = BLACK, 0.
    samples = []
    for t, h, current in points:
        # In the local frame of the sample, the direction to the sun generally
        # differs from its elevation at the camera. Clamp roundoff at the poles.
        radial = (r*star[1] + t*mu)/(SKY.radius + h)
        local = asin(max(-1., min(1., radial)))
        altitude = max(h, ulp(SKY.radius))
        solar = SKY.segment(altitude, local)
        if solar and solar[2]:
            sun_column, sunlight = None, BLACK
        else:
            _, sun_column = SKY.column(altitude, local, SUN_STEPS)
            sunlight = _transmission(sun_column)
        camera = _transmission(.5*(previous + current))
        weight = phase*(current - previous)
        added = tuple(weight*BETA[i]*sunlight[i]*camera[i] for i in range(3))
        total = tuple(total[i]+added[i] for i in range(3))
        samples.append(Sample(t, h, current, sun_column, sunlight, camera, added, total))
        previous = current
    return Ray(d, bool(span and span[2]), mu >= cos(SUN_RADIUS), phase,
               tuple(samples), column, total)


def pixel(height, i, j):
    """Trace an integer pixel index before any annotations or postprocessing."""
    if type(i) is not int or type(j) is not int:
        raise ValueError('Expected integer pixel indices')
    return march(height, panel_ray(i+.5, j+.5))
