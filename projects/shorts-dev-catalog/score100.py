"""Seekable Unity poses for the independent mail van demonstrations in 100-pilot.

tick/60 is progress through a line of speech. u follows the experiment instead:
it can pause for an explanation or repeat to compare two runs. SI units throughout.
The four-corner arrays are FL, FR, BL, BR in the van frame (+X right, +Z forward).
"""
from functools import lru_cache
from math import radians, tau

from axle100 import Van, advance, loads, sample
from springs100 import RADIUS, assists, beam, corner, curb, spin, tire


# In D1..D40 order. Keep the eight gameplay excerpts outside the model.
CUES = (
    (2, 3), (4,), (5, 6), (7, 8), (10,), (11, 12), (13,), (14, 15), (16, 17),
    (18, 19), (20, 21, 22), (24,), (25,), (26, 27), (28,), (29,), (30, 31),
    (32,), (33, 34), (36,), (37,), (38, 39), (40, 41), (42, 43), (45,), (46, 47),
    (48,), (49,), (50,), (52,), (53,), (54, 55), (57,), (58, 59), (61, 62),
    (63,), (64, 65), (66,), (67, 68), (69, 70),
)
VIEWS = {i: view for view, ids in enumerate(CUES, 1) for i in ids}

# Simulation frames at 60 Hz. First contact at 15, last front contact at 26.
# Replay the same input with the wheels invisible, then inspect the front probes.
ROAD = {
    2: (0, 26), 3: (0, 26), **dict.fromkeys(range(4, 9), (26, 26)),
    # Freeze before the sprung body responds, including the force comparison.
    10: (0, 0), 11: (0, 15), 12: (15, 15), 13: (15, 15), 14: (15, 15),
    15: (15, 26), 16: (0, 15), 17: (15, 26),
    # Both runs cross the rear edge at 105. Compare the same free decay interval.
    18: (0, 105), 19: (105, 180), 20: (0, 15), 21: (15, 105), 22: (105, 180),
    # Keep the rigid pose while revealing the internal connections.
    52: (0, 26), 53: (26, 26), 54: (26, 26), 55: (26, 26),
    67: (0, 15), 68: (15, 26), 69: (26, 26), 70: (26, 26),
}

# Endpoints in each experiment's own clock in springs100. Paired runs in
# D18 and D19 both start at t=0 and compare the same one-second interval.
PHASE = {
    24: (0, .25), 25: (.25, .25), 26: (.25, .625), 27: (.625, 1),
    28: (0, 1), 29: (0, 1), 30: (0, 1/6), 31: (1/6, 1),
    32: (0, 1), 33: (0, 1), 34: (1, 1),
    36: (0, 0), 37: (0, 4/16), 38: (4/16, 5/16), 39: (5/16, 5/16),
    40: (5/16, 7/16), 41: (7/16, 8/16), 42: (8/16, 14/16), 43: (14/16, 1),
    45: (0, .25), 46: (.25, .5), 47: (.5, 1), 48: (1, 1),
    49: (0, .5), 50: (.5, 1),
    53: (0, 0), 54: (0, 0), 55: (0, .5),
    57: (0, 0), 58: (0, .5), 59: (.5, .5),
    61: (0, .5), 62: (.5, 1), 63: (0, .5), 64: (.5, .5), 65: (.5, .5),
    66: (.5, 1), 69: (0, .5), 70: (.5, 1),
}


@lru_cache(None)
def _drive(right, damped):
    return Van(damping=Van.damping if damped else 0.), tuple(sample(right, damped))


def _van(row, frame):
    view = row['view']
    van, frames = _drive(view != 9, view == 11)
    index = int(frame)
    _, road, state, pairs = frames[index]
    if frame != index:
        # Slow motion: advance from the previous exact frame. Never interpolate
        # across the curb edge, which would turn a vertical step into a ramp.
        whole, fraction = divmod(4 * (frame - index), 1)
        for _ in range(int(whole)):
            state = advance(van, state, road)
        if fraction:
            state = advance(van, state, road, fraction / 240)
        pairs = loads(van, state, road)
    travel = 2 * frame / 60
    row.update(u=frame / (180 if view in (10, 11) else 26),
               lift=state.lift, bank=state.bank, pitch=state.pitch,
               road=list(road), spring=[c for c, f in pairs], force=[f for c, f in pairs],
               damper=[f - van.spring*c for c, f in pairs],
               up=[state.up + x*state.roll_speed + z*state.pitch_speed
                   for x, z in van.corners],
               speed=2., travel=travel, spin=travel/RADIUS,
               stepZ=van.half_length + .5 - travel)


def pose(i, tick):
    """Sample a line independently, including its two end poses."""
    if type(i) is not int or i not in VIEWS:
        raise ValueError('Expected a demonstration line in 100-pilot')
    if type(tick) is not int or not 0 <= tick <= 60:
        raise ValueError('Expected an integer line tick from 0 through 60')
    view = VIEWS[i]
    row = dict(id=i, view=view, tick=tick, hideWheels=i in (3, 4),
               lift=0., bank=0., pitch=0., spin=0., speed=0., travel=0., stepZ=20.,
               road=[0.]*4, spring=[0.]*4, force=[0.]*4, damper=[0.]*4, up=[0.]*4,
               circle=0., ray=0., z=0., rolling=0., angle=0., lateral=0.,
               assistBank=0., assistSpeed=0., assistTravel=0., hub=RADIUS, contacts=0,
               beam=1., rest=1., load=0.)
    if i in ROAD:
        a, b = ROAD[i]
        _van(row, a + (b-a)*tick/60)
    if i not in PHASE:
        return row

    a, b = PHASE[i]
    u = a + (b-a)*tick/60
    row['u'] = u
    if 12 <= view <= 14:
        s = curb(u)
        travel = s['z_m'] - curb(0)['z_m']
        row.update(z=s['z_m'], circle=s['circle_rise_m'], ray=s['ray_rise_m'],
                   travel=travel, spin=travel/RADIUS)
    elif view in (15, 16):
        # One revolution at a stationary hub, before the 2 m teaching wheel.
        row.update(spin=tau*u, rolling=tau*u*RADIUS)
    elif 17 <= view <= 19:
        s = spin(u)
        row.update(spin=tau*s['turns'], rolling=s['rolling_m'],
                   travel=s['distance_m'], speed=s['speed_mps'])
    elif 20 <= view <= 24:
        s = corner(u)
        row.update(angle=radians(s['travel_deg']), lateral=s['force_fraction'],
                   speed=10.)
    elif 25 <= view <= 29:
        s = assists(u)
        if view <= 27:
            row.update(bank=radians(s['bank_deg']), assistBank=radians(s['assisted_bank_deg']))
        else:
            # Two one-second segments. Integrate the speed ramp for road marks
            # and rolling wheels, including the extra push in the second run.
            t = min(1., 2*u)
            after = max(0., 2*u-1)
            travel = 10*t - 2*t*t + 6*after
            row.update(speed=s['speed_mps'], assistSpeed=s['assisted_speed_mps'],
                       travel=travel, assistTravel=travel+after**2, spin=travel/RADIUS)
    elif view in (33, 34):
        s = tire(u)
        row.update(hub=s['hub_y_m'], contacts=s['contacts'])
    else:
        s = beam(u, hard=view in (36, 37, 38, 40))
        row.update(beam=s['length_m'], rest=s['rest_m'], load=s['force_n'])
    return row


# Alongside each line's endpoints and midpoint, sample either side of step
# changes, peaks of the free oscillation, turns, and crossing the yield load.
EXTRA = {
    2: (34, 35), 3: (34, 35), 7: (15, 45), 11: (59,), 16: (59,),
    18: (8, 9, 15, 16, 53, 54, 59), 19: (4, 20, 36, 52),
    21: (5, 8, 15, 52, 59), 22: (4, 20, 36, 52),
    27: (19, 20), 29: (15, 45), 31: (12, 24, 36, 48),
    32: (10, 20, 40, 50), 33: (10, 20, 40, 50),
    52: (34, 35), 58: (15, 45), 63: (36, 37), 67: (59,), 69: (36, 37),
}


def pilot_rows():
    return [pose(i, tick) for i in VIEWS
            for tick in sorted({0, 30, 60, *EXTRA.get(i, ())})]
