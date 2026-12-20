"""CPU reference for the attic in trials/110-lead.json, in metres.

The eye is (0, 1.5, 0). +X is right, +Y up and +Z towards the rear wall.
UVs start at bottom left. One linear light channel, uniform dust, isotropic
single scattering. The optical constants and screen filter are illustrative.
The caller supplies the first surface's world Z and outgoing radiance. The
aperture is the only solar occluder. This does not model the game renderer.
"""
from dataclasses import dataclass
from math import ceil, cos, exp, floor, hypot, isfinite, pi, radians, sin


SIZE = 1080
CAMERA = (0., 1.5, 0.)
WALL = 6.
WINDOW_X = (-1.8, -.6)
WINDOW_Y = (.6, 2.4)
PLANK_Y = (1.45, 1.55)
SUN = (-.4, 0., 1.)  # direction towards sun, unnormalised
FORWARD = (0., 0., 1.)
TRACK = (0., .1, 1.)  # D7–8: one fixed world ray above the shadow
COLUMNS, LAYERS = 45, 12
STEP = WALL / LAYERS
EXTINCTION, SCATTERING = .16, .12  # inverse metres at unit dust density
PHASE = 1 / (4*pi)
SUNLIGHT = 8.
EPS = 1e-12  # Include centres on the aperture and plank edges despite roundoff.


def pixel_uv(x, y):
    if any(type(v) is not int or not 0 <= v < SIZE for v in (x, y)):
        raise ValueError('Expected a pixel in the 1080 square')
    return (x+.5)/SIZE, (y+.5)/SIZE


def _rotation(yaw):
    a = radians(yaw)
    return cos(a), sin(a)


def project(direction, yaw=0.):
    """World direction to UV. Keep coordinates beyond the image for D7–8."""
    x, y, z = direction
    c, s = _rotation(yaw)
    front = x*s + z*c
    if front <= 0 or not all(map(isfinite, (x, y, z, front))):
        raise ValueError('Expected a direction in front of the camera')
    # The square frame has tan(half FOV) = .5, so focal length = 1 UV unit.
    return .5 + (x*c-z*s)/front, .5 + y/front


def view_ray(uv, yaw=0.):
    u, v = uv
    if not (0 <= u <= 1 and 0 <= v <= 1):
        raise ValueError('Outside the viewport')
    c, s = _rotation(yaw)
    return (u-.5)*c+s, v-.5, c-(u-.5)*s


def aperture(x, y, plank):
    """The opaque board spans the whole opening at z=6."""
    return (WINDOW_X[0]-EPS <= x <= WINDOW_X[1]+EPS and WINDOW_Y[0]-EPS <= y <= WINDOW_Y[1]+EPS
            and not (plank and PLANK_Y[0]-EPS <= y <= PLANK_Y[1]+EPS))


@dataclass(frozen=True)
class Light:
    scattered: float
    transmission: float

    def linear(self, surface):
        if not isfinite(surface) or surface < 0:
            raise ValueError('Expected nonnegative linear surface radiance')
        return self.scattered + self.transmission*surface


@dataclass(frozen=True)
class Sample:
    point: tuple[float, float, float]
    window: tuple[float, float, float]
    lit: bool
    length: float
    sun_transmission: float
    eye_transmission: float
    added: float
    accumulated: Light  # from the eye through the far face of this cell


@dataclass(frozen=True)
class Ray:
    samples: tuple[Sample, ...]

    @property
    def lit_z(self):
        return [p.point[2] for p in self.samples if p.lit]

    @property
    def result(self):
        return self.samples[-1].accumulated if self.samples else Light(0., 1.)


def march(direction=FORWARD, *, plank=True, dust=1., depth=WALL):
    """D1–6. Integrate to the first surface, shortening the last step if needed."""
    x, y, z = direction
    if not (0 <= depth <= WALL and dust >= 0 and z > 0
            and all(map(isfinite, (x, y, z, dust)))):
        raise ValueError('Invalid direction, dust or surface depth')
    sx, sy = x/z, y/z
    scale = hypot(sx, sy, 1)
    sigma = EXTINCTION*dust
    strength = SUNLIGHT*SCATTERING*dust*PHASE
    samples = []
    total = 0.
    for layer in range(LAYERS):
        near = layer*STEP
        if near >= depth:
            break
        far = min(near+STEP, depth)
        mid = (near+far)/2
        point = (sx*mid, CAMERA[1]+sy*mid, mid)
        window = (point[0]+SUN[0]*(WALL-mid), point[1], WALL)
        lit = aperture(window[0], window[1], plank)
        # Midpoint weights use actual path length, not the difference in Z.
        ds = scale*(far-near)
        sun = exp(-sigma*hypot(*SUN)*(WALL-mid))
        eye = exp(-sigma*scale*mid)
        added = strength*sun*eye*ds if lit else 0.
        total += added
        through = Light(total, exp(-sigma*scale*far))
        samples.append(Sample(point, window, lit, ds, sun, eye, added, through))
    return Ray(tuple(samples))


def mask(uv, yaw=0., plank=True):
    """White window only. All other source pixels, including offscreen, are black."""
    u, v = uv
    if not (0 <= u <= 1 and 0 <= v <= 1):
        return False
    x, y, z = view_ray(uv, yaw)
    return z > 0 and aperture(WALL*x/z, CAMERA[1]+WALL*y/z, plank)


def mask_pixels(yaw=0., plank=True, size=SIZE):
    """Count white pixel centres analytically per column. Yaw keeps edges vertical."""
    if type(size) is not int or size < 1:
        raise ValueError('Expected a positive square image size')
    count = 0
    for i in range(size):
        x, _, z = view_ray(((i+.5)/size, .5), yaw)
        if z <= 0 or not WINDOW_X[0]-EPS <= WALL*x/z <= WINDOW_X[1]+EPS:
            continue

        def rows(bounds):
            lower, upper = bounds
            a, b = (size*(.5+(y-CAMERA[1])*z/WALL)-.5 for y in (lower-EPS, upper+EPS))
            return max(0, min(size-1, floor(b))-max(0, ceil(a))+1)

        count += rows(WINDOW_Y) - (rows(PLANK_Y) if plank else 0)
    return count


def screen_filter(uv, yaw=0., plank=True):
    """D7–8. 32 midpoint taps towards the projected sun, with a fixed decay."""
    u, v = uv
    if not (0 <= u <= 1 and 0 <= v <= 1):
        raise ValueError('Outside the viewport')
    a, b = project(SUN, yaw)
    white = total = 0.
    for i in range(32):
        p = (i+.5)/32
        weight = .95**i
        if mask((u+(a-u)*p, v+(b-v)*p), yaw, plank):
            white += weight
        total += weight
    return white/total


def comparison(yaw):
    """Separate diagnostics. The screen-mask response is not physical radiance."""
    uv = project(TRACK, yaw)
    ray = march(view_ray(uv, yaw))
    return dict(yaw=yaw, uv=uv, maskPixels=mask_pixels(yaw),
                screen=screen_filter(uv, yaw), litZ=ray.lit_z, scattered=ray.result.scattered)


def _weights(position, count):
    # Linear interpolation, clamped to the centres of the two outermost cells.
    pos = max(0., min(count-1., position))
    k = floor(pos)
    yield k, 1-(pos-k)
    if pos > k:
        yield k+1, pos-k


class Grid:
    """D9–12. Store one integrated ray per cell column at the initial yaw.

    Layers use linear Z. Index 0 has no dust in front and index 12 reaches
    the rear wall. Neighbouring pixels interpolate both accumulated quantities
    at their own surface depth, before adding the full-resolution surface.
    """
    def __init__(self, rows, *, plank=True, dust=1.):
        if type(rows) is not int or rows not in (8, 64):
            raise ValueError('Compare the eight- and 64-row configurations')
        self.rows = rows
        self.cells = COLUMNS*rows*LAYERS
        self.rays = tuple(tuple(
            march(view_ray(((x+.5)/COLUMNS, (y+.5)/rows)), plank=plank, dust=dust)
            for x in range(COLUMNS)) for y in range(rows))

    def read(self, uv, depth=WALL):
        u, v = uv
        if not (0 <= u <= 1 and 0 <= v <= 1 and 0 <= depth <= WALL):
            raise ValueError('Outside the sampled volume')
        scattered = transmission = 0.
        for y, wy in _weights(v*self.rows-.5, self.rows):
            for x, wx in _weights(u*COLUMNS-.5, COLUMNS):
                samples = self.rays[y][x].samples
                for z, wz in _weights(depth/STEP, LAYERS+1):
                    light = samples[z-1].accumulated if z else Light(0., 1.)
                    weight = wx*wy*wz
                    scattered += weight*light.scattered
                    transmission += weight*light.transmission
        return Light(scattered, transmission)


def reference():
    """Small numeric trace for comparison with a future native capture."""
    uv = pixel_uv(539, 539)
    ray = view_ray(uv)
    cases = {}
    for label, dust, plank in [('clear', 0., False), ('dust', 1., False), ('blocked', 1., True)]:
        r = march(ray, dust=dust, plank=plank)
        cases[label] = dict(litZ=r.lit_z, added=[p.added for p in r.samples],
                            scattered=r.result.scattered, transmission=r.result.transmission)
    grids = []
    for rows, plank in [(8, True), (64, True), (64, False)]:
        g = Grid(rows, plank=plank)
        grids.append(dict(rows=rows, plank=plank, cells=g.cells, centre=g.read(uv).scattered,
                          above=g.read((.5, .6)).scattered, below=g.read((.5, .4)).scattered))
    return dict(pixel=(539, 539), cases=cases, camera=[comparison(a) for a in (0., 10., 22.)],
                grids=grids)


if __name__ == '__main__':
    import json
    print(json.dumps(reference(), indent=2, allow_nan=False))
