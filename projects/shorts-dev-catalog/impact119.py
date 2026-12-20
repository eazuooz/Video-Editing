"""Episode 119. Diagnostic fixtures for the separate Unity ragdoll test.
Distances in m, signed rotations in degrees and impulses in N s.
"""
from math import cos, sin, radians, sqrt

LIMITS = (0, 110)  # bench stop angles, not clinical range data
STEP = 0.30
RISE = 0.18


def shin(flexion, constrained=True):
    """Side view. Facing right, +x forward, +y up, knee at (0,0)."""
    low, high = LIMITS
    angle = max(low, min(high, flexion)) if constrained else flexion
    return dict(request=flexion, angle=angle, blocked=angle != flexion,
                ankle=[-0.4 * sin(radians(angle)), -0.4 * cos(radians(angle))])


def impulse(height, sideways=2.0):
    """A free 4 kg block before constraint resolution. Compare equal linear impulses."""
    if not -.30 <= height <= .30:
        raise ValueError(height)
    return dict(height=height, push=sideways, deltaV=sideways / 4,
                deltaL=-height * sideways)


def contact(x, bottom, surface):
    """Time of first contact of a free falling point probe. No rebounds or joint prediction."""
    if bottom < 0 or surface not in ('flat','stairs') or not 0 <= x < 5 * STEP:
        raise ValueError((x, bottom, surface))
    stair = max(n for n in range(5) if x >= n * STEP)
    ground = 0 if surface == 'flat' else -RISE * stair
    return dict(tread=stair if surface=='stairs' else 0,
                surfaceHeight=ground, seconds=sqrt(2 * (bottom-ground)/9.81))


def report():
    positions = [.15, .45]
    trials = {surface:[contact(x,.36,surface) for x in positions]
              for surface in ('flat', 'stairs')}
    return dict(contacts=trials, probes=positions, limits=list(LIMITS),
                hinges=[shin(-30, False), shin(-30), shin(75), shin(140)],
                impulse=[impulse(y) for y in (0,.25,-.25)],
                transition='Use the final two animated transforms of each bone to carry velocity into physics.',
                runtimeRequired=['pose continuity','first contact frame and collider','joint travel',
                                 'balance and settling on both surfaces','rotation direction after impulse'],
                unityCaptured=False)
