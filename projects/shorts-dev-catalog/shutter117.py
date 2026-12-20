"""Episode 117. Exposure model for a marked rotor and a tracking shot.
The windmill is our test instrument. These are not settings read from a game.
"""
from fractions import Fraction
from math import cos, radians, sin


def exposure(fps, shutter):
    """Fraction of one second. Zero represents a hypothetical single sample."""
    if type(fps) is not int or fps <= 0 or type(shutter) is not int or not 0 <= shutter <= 360:
        raise ValueError((fps, shutter))
    return Fraction(shutter, 360 * fps)


def rotor(frame, fps, shutter, turns=1, radius=160, count=33):
    """A centered shutter. Integrate linear colour at midpoints, mark true edges separately."""
    if type(frame) is not int or frame < 0 or type(count) is not int or count < 1 or radius <= 0:
        raise ValueError((frame, count, radius))
    seconds = exposure(fps, shutter)
    center = 360 * turns * Fraction(frame, fps)
    sweep = seconds * turns * 360
    start, stop = center - sweep / 2, center + sweep / 2
    if not sweep:
        count = 1
    angles = [start + sweep * Fraction(2 * k + 1, 2 * count) for k in range(count)]
    def xy(angle):
        a = radians(angle)
        return radius * sin(a), radius * cos(a)
    return dict(center=float(center), openDeg=float(start), closeDeg=float(stop),
                sweep=float(sweep), step=360 * turns / fps, seconds=float(seconds),
                samples=[float(a) for a in angles], edgePoints=[xy(start), xy(stop)],
                tipArc=radius * abs(radians(sweep)), weight=1 / count)


def pan(fps, shutter, subject=12, camera=12, pixels_per_metre=80):
    """Orthographic side view with lateral speeds in m/s. Signed travel in pixels."""
    if pixels_per_metre <= 0:
        raise ValueError(pixels_per_metre)
    duration = exposure(fps, shutter)
    def travel(speed):
        return float((speed - camera) * duration * pixels_per_metre)
    return dict(car=travel(subject), post=travel(0), uniformCar=travel(0))


def report():
    samples = [(24, 180, 1), (30, 0, 1), (30, 180, 1), (60, 180, 1),
               (60, 180, 2), (30, 90, 1)]
    rows = []
    for fps, shutter, turns in samples:
        v = rotor(0, fps, shutter, turns)
        rows.append(dict(fps=fps, shutter=shutter, rps=turns, step=v['step'],
                         sweep=v['sweep'], seconds=str(exposure(fps, shutter)),
                         arcPx=round(v['tipArc'], 4)))
    return dict(rotor=rows, cameraFixed=pan(30, 180, camera=0),
                following=pan(30, 180), radiusPx=160, renderFps=60,
                sampleCount=33, method='midpoint, equal linear weights, constant angular speed',
                note='24 fps is illustrated by single exposures, not played back as uniform 60 fps.')
