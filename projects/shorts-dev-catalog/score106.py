"""Seekable, 60 Hz teaching poses for D1..D14. No training, engine or media I/O.

pose(cue, tick) uses the one-second pilot clock with both endpoints. For a
recorded cue of N frames pass last_tick=N-1 and iterate range(N). 'seconds'
is elapsed time in the cue, 'u' its normalized progress. The experiment clocks
are shared by all compared machines, including the two disturbed controllers.

Unity JsonUtility rows use centimetres, degrees, +Y up and -Z toward camera.
eye, aim are world XYZ. ortho is half the vertical field for a square view.
Entity arrays run left to right. focus=-1 means all. A jack's centre is
(x,height,0), its four shoes are at relative x=+/-30,z=+/-16, y=0. slot
is the distance along the sloping deck from centre to either swivel pin.
goal: 0 hidden, 1 level, 2 centre height, 3 both. Commands are in cm.
sensor is an intensity. scanL/R are moving light heights along the posts,
not state inputs. lookupL/R stay at the last discrete control sample.
mode 1 is a separate illustration, never a trained recovery trajectory.
hip, knee, foot hold world XYZ triples per leg, FL FR BL BR per entity.
motion: 0 jack, 1 roll, 2 extend, 3 diagonal steps, 4 hop.
"""
from functools import lru_cache
import json
from math import atan2, cos, degrees, floor, hypot, pi, sin, sqrt
from pathlib import Path
from random import Random

import recovery106 as lab

FPS = 60
CUES = ((3, 5), (6, 10), (11, 14), (15, 18), (19, 23), (24, 27),
        (28, 30), (31, 34), (36, 38), (39, 42), (43, 48), (49, 51),
        (52, 55), (59, 62))
VIEWS = {i: v for v, (a, b) in enumerate(CUES, 1) for i in range(a, b+1)}
LEFT, RIGHT, LEVEL, HEIGHT, COMMAND, SCORE, SENSOR, DROP, PAIR, CONCEPT = (
    1, 2, 4, 8, 16, 32, 64, 128, 256, 512)
START = (2, 6)
JOINT = 17.0
LEGS = ((-1, -1), (1, -1), (-1, 1), (1, 1))


def clamp(t):
    return max(0., min(1., t))


def smooth(t):
    t = clamp(t)
    return t*t*(3-2*t)


def lengths(s):
    p = lab.pose(s)
    return p['left'], p['right']


@lru_cache(maxsize=1)
def paths():
    # Replay the actual frozen policies, not hand-written target keyframes.
    proof = json.loads(Path(__file__).with_name('trials').joinpath('106-recovery.json').read_bytes())
    traces = []
    policies = {}
    for goal in lab.GOALS:
        table = {(a, b): (l, r) for a, b, l, r in proof['results'][goal]['table']}
        policies[goal] = table
        trace = lab.play(table, START)
        if not lab.reached(trace[-1], goal):
            raise ValueError('Incomplete policy')
        traces.append(trace)
    # Drop the left jack by two increments once, then compare the recorded
    # commands and fresh lookups.
    nominal = traces[2]
    table = policies['both']
    disturbed = (nominal[1][0]-2, nominal[1][1])
    fixed = [disturbed]
    for step in nominal[1:-1]:
        fixed.append(lab.advance(fixed[-1], table[step]))
    measured = lab.play(table, disturbed)
    for name, trace in (('fixed', fixed), ('measured', measured)):
        if [lab.pose(s) for s in trace] != proof['disturbance'][name]:
            raise ValueError('Unexpected disturbance trajectory')
    # First exploration action actually drawn at START in train('level').
    rng = Random(106)
    options = [s for s in lab.STATES if not lab.reached(s, 'level')]
    rng.shuffle(options)
    choices = {s: lab.ACTIONS[rng.randrange(len(lab.ACTIONS))] for s in options}
    explore = [START, lab.advance(START, choices[START])]
    return tuple(tuple(map(lengths, run)) for run in (*traces, fixed, measured, explore))


def camera(row, centre, y, size, side=0., above=25.):
    row.update(eye=[centre+side, y+above, -240.], aim=[centre, y, 0.], ortho=size)


def jack(row, x, trace, step, goal=0, sensor=0., memory=None):
    k = max(0, min(len(trace)-1, floor(step)))
    a, b = trace[k], trace[min(k+1, len(trace)-1)]
    dl, dr = b[0]-a[0], b[1]-a[1]
    t = smooth(step-k)
    l, r = a[0]+dl*t, a[1]+dr*t
    h = .5*(l+r)
    done = (False, l == r, h == lab.TARGET, l == r == lab.TARGET)[goal]
    read = memory[k] if memory is not None else a
    scan = .5-.5*cos(2*pi*row['u'])
    for key, value in dict(x=x, left=l, right=r, height=h, tilt=degrees(atan2(r-l, lab.WIDTH)),
                           slot=hypot(lab.WIDTH, r-l)/2, goal=goal, success=int(done),
                           sensor=sensor, scanL=l*scan, scanR=r*scan,
                           commandL=dl, commandR=dr, lookupL=read[0],
                           lookupR=read[1], motion=0).items():
        row[key].append(value)


def platforms(row, i, t):
    level, high, both, fixed, measured, explore = paths()
    view = row['view']
    row.update(mode=0, count=1)
    camera(row, 0., 34., 58.)
    if view in (1, 14):
        row.update(count=3, marks=PAIR)
        camera(row, 0., 33., 158., above=15.)
        # Same four command intervals. Shorter policies hold their final pose.
        step = max(0., (i-4+t)*4 if view == 1 else (i-60+t)*2)
        for j, trace in enumerate((level, high, both)):
            jack(row, (j-1)*100., trace, step, 0 if view == 1 else j+1)
        if view == 1:
            row['success'] = [int(step >= len(run)-1) for run in (level, high, both)]
        if i == 5:
            row['focus'] = 2
        return
    if view == 2:
        zoom = smooth(t) if i == 6 else 1.
        camera(row, 0., 34., 78.-20.*zoom, 58.*(1-zoom))
        row['marks'] = {6: 0, 7: LEFT, 8: LEFT|RIGHT}.get(i, LEFT|RIGHT|COMMAND)
        jack(row, 0., level[:1], 0., sensor=clamp(i-7+t))
    elif view == 3:
        row['marks'] = LEFT|RIGHT|SENSOR | (COMMAND if i >= 12 else 0)
        # Show extend, retract and hold before the seeded exploration example.
        if i == 12:
            jack(row, 0., (level[0], (25, 40), level[0]), 2*t, sensor=1.)
        elif i == 14:
            jack(row, 0., explore, t, sensor=1.)
        else:
            jack(row, 0., level[:1], 0., sensor=1.)
    elif view in (4, 5):
        row['marks'] = LEVEL|SCORE|COMMAND
        # Isolated numerical example: two updates from Q=0, not a claim about
        # when those updates occurred in the random training run.
        step = clamp(i-16+t) + clamp(i-19+t)
        if i >= 21:
            step = 2.-smooth(t) if i == 21 else 1.
        jack(row, 0., level, step, 1, sensor=1.)
        cost = 1.+.1*sum(abs(a-b)/5 for a,b in zip(level[0], level[1]))
        terminal = 12.-cost
        row['cost'] = cost if i >= 16 else 0.
        row['reward'] = 12. if 19 <= i <= 20 and step == 2. else 0.
        if i == 20:
            row.update(qTarget=terminal, qNew=.45*terminal*smooth(t))
        if i >= 21:
            future = .45*terminal
            target = -cost+.92*future
            row.update(qNext=future, qTarget=target, qNew=.45*target*smooth(i-22+t))
            row['marks'] |= PAIR
    elif view in (6, 7, 8):
        goal = view-5
        row['marks'] = (LEVEL, HEIGHT, LEVEL|HEIGHT)[goal-1] | LEFT|RIGHT
        step = (i-CUES[view-1][0]+t)*(2 if view == 8 else 1)
        jack(row, 0., (level, high, both)[goal-1], step, goal, sensor=1.)
    elif view in (9, 10):
        # One shared 40-tick command clock; the 20-tick drop isn't a command.
        clock = round((i-36+t)*FPS, 9)
        lowered = smooth((clock-40)/20)
        row.update(count=2, focus=0 if view == 9 else 1, drop=10.*lowered,
                   marks=PAIR|LEVEL|HEIGHT|COMMAND|(DROP if i == 36 else SENSOR))
        camera(row, 0., 33., 111., above=18.)
        for side, trace in enumerate((fixed, measured)):
            x = (side-.5)*105.
            if clock < 40:
                jack(row, x, both[:2], clock/40, 3, sensor=float(side))
            elif clock < 60:
                jack(row, x, [(both[1][0]-10*lowered, both[1][1])], 0., 3,
                     sensor=float(side))
            else:
                # Replay indexes the nominal states, feedback the measured ones.
                jack(row, x, trace, (clock-60)/40, 3, sensor=float(side),
                     memory=None if side else both[1:])
    else:  # D11 opens by reminding the viewer which experiment had fixed shoes.
        row['marks'] = LEFT|RIGHT
        jack(row, 0., both[-1:], 0., 3)

def rolling(angle):
    """Roll clockwise on the two chassis corners then the feet, without sliding."""
    switch = atan2(17-8, 14-12)
    total = 0.
    for a, b, x, y in ((pi, pi/2, -14, 8), (pi/2, switch, -14, -8),
                        (switch, 0., -12, -17)):
        end = max(b, min(a, angle))
        total += x*(cos(a)-cos(end))-y*(sin(a)-sin(end))
    height = max(14*sin(angle)+8*abs(cos(angle)), 12*sin(angle)+17*cos(angle))
    return total, height


def gait(frame, hop):
    """A 16 cm stride per second. Rise and land on the same contact plane."""
    cycle, tick = divmod(frame, FPS)
    u = tick/FPS
    base = 16*cycle
    if hop:
        # 0.4 s of free flight. Match vertical speed at takeoff and landing
        # with a crouch on either side. This is a kinematic teaching example.
        air = clamp((tick-18)/24)
        flight = .5*981*.4**2*air*(1-air)
        q = clamp(min(tick, FPS-tick)/18)
        crouch = 196.2*.3*q*q*(1-q)
        lift = flight + 3*sin(pi*air)**2 if 0 < air < 1 else 0.
        x = base+16*air
        return x, 26+flight-crouch, [(x, lift)]*4
    steps = []
    for j in range(4):
        swing = clamp(2*u-(j in (1, 2)))
        lift = 6*sin(pi*swing)**2 if 0 < swing < 1 else 0.
        steps.append((base+16*smooth(swing), lift))
    return base+16*u, 26+sin(2*pi*u)**2, steps


def walker(row, lane, action, frame):
    # Hip spacing 24 x 32 cm. Body half-width 14, half-height 8.
    # D11 rolls about Z, then walks towards -Z. D12/13 face +X.
    angle = 0.
    side_view = row['view'] in (12, 13)
    sideways = 0.
    if action == 1:
        angle = pi*(1-smooth(frame/FPS))
        travelled, y = rolling(angle)
        sideways = travelled-rolling(0.)[0]
        advance, steps = 0., [(0., y-17.)]*4
    elif action == 2:
        advance, y, steps = 0., 17+9*smooth(frame/30), [(0., 0.)]*4
    else:
        advance, y, steps = gait(frame, action == 4)
    x, z = (lane+advance, 0.) if side_view else (lane+sideways, -advance)
    for key, val in dict(x=x, bodyZ=z, bodyY=y, roll=degrees(angle),
                         yaw=-90. if side_view else 0., motion=action,
                         travel=advance).items():
        row[key].append(val)

    def world(a, b, c):
        if side_view:
            return [x-c, y+b, z+a]
        return [x+a*cos(angle)-b*sin(angle), y+a*sin(angle)+b*cos(angle), z+c]

    for (side, end), (offset, lift) in zip(LEGS, steps):
        # Two rigid 17 cm links with a knee in the sagittal plane. The knee
        # points away from the centre so the front and back never cross.
        dy, dz = lift-y, advance-offset
        d = hypot(dy, dz)
        if not 0 < d <= 2*JOINT:
            raise ValueError('Foot out of reach')
        bend = end*sqrt(JOINT**2-d*d/4)/d
        a, c = side*12., end*16.
        hip = world(a, 0., c)
        knee = world(a, dy/2+dz*bend, c+dz/2-dy*bend)
        foot = world(a, dy, c+dz)
        if abs(foot[1]) < 1e-8:
            foot[1] = 0.
        row['hip'].extend(hip)
        row['knee'].extend(knee)
        row['foot'].extend(foot)
        row['contact'].append(int(foot[1] == 0.))


def illustration(row, i, t):
    row.update(mode=1, marks=CONCEPT)
    if row['view'] == 11:
        row['count'] = 1
        if i <= 46:
            action, frame = 1, FPS*clamp(i-46+t)
        elif i == 47 and t < .5:
            action, frame = 2, FPS*t
        else:
            action, frame = 3, FPS*clamp(i-47.5+t)
        walker(row, 0., action, frame)
        camera(row, row['x'][0], 24., 58., 55., 48.)
        row['aim'][2] = row['bodyZ'][0]
        row['eye'][2] += row['bodyZ'][0]
    else:
        row.update(count=2, marks=PAIR|CONCEPT)
        start = CUES[row['view']-1][0]
        frame = min(180., round((i-start+t)*FPS, 9))
        for lane, action in ((-55., 3), (55., 4)):
            walker(row, lane, action, frame)
        camera(row, 24., 25., 132., above=44.)
        if row['view'] == 13:
            # Previous and current example poses. No classifier, style values
            # or fictional learned scores are inferred from contact flags.
            prev = {key: [] for key in ARRAYS}
            prev['view'] = 13
            for lane, action in ((-55., 3), (55., 4)):
                walker(prev, lane, action, max(0., frame-1))
            row.update(prevFoot=prev['foot'], prevContact=prev['contact'],
                       prevBodyY=prev['bodyY'], prevX=prev['x'])
            if i >= 54:
                row['marks'] |= SCORE


ARRAYS = ('x left right height tilt slot goal success sensor scanL scanR commandL commandR '
          'lookupL lookupR motion bodyY bodyZ roll yaw hip knee foot contact travel '
          'prevFoot prevContact prevBodyY prevX').split()


def pose(i, tick, last_tick=FPS):
    """Use the same per-line endpoints when actual PCM cue lengths are available."""
    if type(i) is not int or i not in VIEWS:
        raise ValueError('Expected a demonstration line in 106-pilot')
    if type(last_tick) is not int or last_tick < 1 or type(tick) is not int or not 0 <= tick <= last_tick:
        raise ValueError('Expected an integer frame index in the cue')
    v = VIEWS[i]
    t = tick/last_tick
    row = {key: [] for key in ARRAYS}
    row.update(id=i, tick=tick, lastTick=last_tick, seconds=tick/FPS, u=t, view=v,
               stage=i-CUES[v-1][0], focus=-1, goalY=float(lab.TARGET), marks=0,
               drop=0., cost=0., reward=0., qNext=0., qTarget=0., qNew=0.)
    if 44 <= i <= 55:
        illustration(row, i, t)
    else:
        platforms(row, i, t)
    return row


def scene(row):
    if row != pose(row['id'], row['tick'], row['lastTick']):
        raise ValueError('Unexpected 106 pose')
    return row


# Bracket command changes, contact switches, takeoff, landing and compression.
EXTRA = {4: (15, 45), 12: (15, 45), 16: (15, 45), 19: (15, 45),
         31: (15, 45), 32: (15, 45), 36: (20, 39, 40, 41, 50),
         37: (20, 39, 40, 41), 38: (19, 20, 21, 40),
         39: (20, 39, 40, 41), 40: (19, 20, 21),
         46: (15, 29, 31, 32, 33, 34, 45, 59), 47: (15, 29, 31, 45), 48: (1, 15, 29, 31)}
for cue in range(49, 55):
    EXTRA[cue] = (1, 12, 15, 18, 19, 29, 31, 41, 42, 45, 48, 59)


def pilot():
    for i in VIEWS:
        for tick in sorted({0, 30, 60, *EXTRA.get(i, ())}):
            yield pose(i, tick)


def pilot_rows():
    return list(pilot())
