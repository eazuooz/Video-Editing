"""Independent teaching models for the mail van, not measured game parameters.

Each scene can be sampled in any order at progress u in [0, 1].
Unity axes are +Z forward, +X right and +Y up. Lengths are in metres.
"""
from math import cos, pi, radians, sin, sqrt


RADIUS = .32931143513689887  # Scaled wheel from trials/100-van.json


def curb(u, radius=RADIUS):
    """Compare a rigid circle and a centre ray crossing the leading edge at z=0."""
    height = .08
    if radius <= height:
        raise ValueError('This climb assumes a wheel radius greater than the step')
    lead = sqrt(radius**2 - (radius - height)**2)
    z = (2*u - 1.5)*lead  # First touch at 1/4, ray reaches the edge at 3/4.
    rise = 0. if z <= -lead else height + sqrt(radius**2 - min(z, 0.)**2) - radius
    return dict(radius_m=radius, step_m=height, lead_m=lead, z_m=z,
                circle_rise_m=rise, ray_rise_m=height if z >= 0 else 0.)


def spin(u):
    """Separate one-second straight-line example with a round-number circumference."""
    circumference, rps, speed = 2., 6., 10.
    rolling = circumference*rps
    return dict(circumference_m=circumference, rps=rps, turns=rps*u,
                rolling_mps=rolling, speed_mps=speed, excess_mps=rolling-speed,
                rolling_m=rolling*u, distance_m=speed*u)


def corner(u):
    """Sweep the direction of travel away from +Z at fixed speed.

    Lateral force opposes the rightward slide. Magnitude is relative to its peak.
    """
    peak = 8.
    angle = 2*peak*u
    t = angle/peak - 1
    force = 1 - t*t if t <= 0 else 1 - .4*t*t*(3-2*t)
    return dict(heading_deg=0., travel_deg=angle, peak_deg=peak,
                vx_mps=10*sin(radians(angle)), vz_mps=10*cos(radians(angle)),
                force_fraction=force, force_x=-force)


def assists(u):
    """Same tilt and speed loss until halfway. Then compare two separate aids."""
    load = min(2*u, 1.)
    aid = max(2*u-1, 0.)
    bank, speed = 15*load, 10-4*load
    # Static roll under the same moment with up to triple the restoring stiffness.
    return dict(bank_deg=bank, assisted_bank_deg=bank/(1+2*aid),
                speed_mps=speed, assisted_speed_mps=speed+2*aid)


def _load(u):
    return .5*(1-cos(2*pi*u))


def tire(u):
    """Lower the hub and constrain the tread points to the floor, then release."""
    hub = RADIUS - .05*_load(u)
    points = []
    for i in range(24):
        a = 2*pi*i/24
        points.append(dict(z=RADIUS*sin(a), y=max(0., hub-RADIUS*cos(a))))
    return dict(hub_y_m=hub, points=points,
                contacts=sum(p['y'] == 0 for p in points))


def beam(u, hard=False):
    """Slowly compress two equal point masses linked by a one-metre spring.

    Above 2 kN the link shortens permanently in proportion to the greatest
    overload so far. Free acceleration is per point if the load were removed now.
    """
    mass, stiffness = 10., 20000.
    peak = 3000. if hard else 1000.
    force = peak*_load(u)
    maximum_seen = force if u < .5 else peak
    rest = 1 - max(0., maximum_seen-2000)/10000
    return dict(node_kg=mass, force_n=force, free_accel_mps2=force/mass,
                rest_m=rest, length_m=rest-force/stiffness)
