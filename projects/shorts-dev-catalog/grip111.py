"""Independent concertina demonstration in cm and degrees. No asset or game measurements.

+x is the performer's left, +y up, +z forward. Grip frames use yaw and translation;
the elbows move in 3-D. The rigid palm contact is a point, not a finger collision test.
"""
from dataclasses import dataclass
from hashlib import sha256
import json
from math import acos, cos, degrees, dist, hypot, isfinite, pi, radians, sin
from pathlib import Path

BASE = Path(__file__).resolve().parent
PLAN = BASE/'drafts/111-pilot.json'
LEAD = BASE/'trials/111-lead.json'
FPS = 60
UPPER, FORE = 30., 27.
LEFT, RIGHT = (18., 0., 0.), (-18., 0., 0.)
DOWN = (0., -1., 0.)
SMALL, LARGE = (34., 46.), (50., 66.)  # Closed/open distances between end plates.
OUT = 18.  # Outward travel of the left handle on its rail.
EPS = 1e-9
CUES = ((4,7), (8,12), (13,15), (16,21), (22,28), (29,32), (35,38), (39,41))


def add(a, b):
    return tuple(x+y for x,y in zip(a,b))


def scale(a, k):
    return tuple(x*k for x in a)


def sub(a, b):
    return add(a, scale(b, -1))


def dot(a, b):
    return sum(x*y for x,y in zip(a,b))


def cross(a, b):
    x,y,z = a
    u,v,w = b
    return (y*w-z*v, z*u-x*w, x*v-y*u)


def project(vector, axis):
    return sub(vector, scale(axis, dot(vector, axis)))


def rotate(v, yaw):
    x,y,z = v
    c, s = cos(radians(yaw)), sin(radians(yaw))
    return (x*c + z*s, y, z*c - x*s)


@dataclass(frozen=True)
class Pose:
    p: tuple
    yaw: float = 0.

    def __matmul__(self, local):
        return Pose(add(self.p, rotate(local.p, self.yaw)), self.yaw+local.yaw)

    def inverse(self):
        return Pose(rotate(scale(self.p, -1), -self.yaw), -self.yaw)


# Hand-to-contact transforms are fixed across all widths. Keep the rail on the
# performer-facing side of the end plate, away from the changing bellows scale.
LEFT_GRIP = Pose((-5., 1., 6.), -15.)
RIGHT_GRIP = Pose((5., 1., 6.), 15.)
RIGHT_SOCKET = Pose((0., 0., -6.))
BASE_RIGHT = Pose((-17., -18., 36.)) @ RIGHT_GRIP.inverse()


def solve(shoulder, target, guide=DOWN, previous=None, a=UPPER, b=FORE):
    """Two rigid segments with a projected bend guide. Keep the requested point intact."""
    if any(len(v) != 3 or not all(map(isfinite, v))
           for v in (shoulder, target, guide) + (() if previous is None else (previous,))):
        raise ValueError('Finite 3-D inputs required')
    if not all(isfinite(k) and k > EPS for k in (a,b)):
        raise ValueError('Positive bone lengths required')
    delta = sub(target, shoulder)
    requested = hypot(*delta)
    if requested <= EPS:
        raise ValueError('Coincident shoulder and target have no reference axis')
    axis = scale(delta, 1/requested)
    low, high = abs(a-b), a+b
    reach = max(low, min(requested, high))
    along = (a*a-b*b + reach*reach)/(2*reach)
    straight = reach == high or reach == low
    height = 0. if straight else (max(0., a*a-along*along))**.5
    bend = project(guide, axis)
    if previous is not None and (straight or hypot(*bend) <= EPS):
        bend = project(previous, axis)
    if hypot(*bend) <= EPS:
        raise ValueError('A transverse guide or last valid bend is required')
    bend = scale(bend, 1/hypot(*bend))
    elbow = add(shoulder, add(scale(axis, along), scale(bend, height)))
    wrist = add(shoulder, scale(axis, reach))
    cosine = (a*a+b*b-reach*reach)/(2*a*b)
    return dict(shoulder=shoulder, elbow=elbow, wrist=wrist, bend=bend,
                elbowDegrees=degrees(acos(max(-1., min(1., cosine)))),
                lengths=(dist(shoulder, elbow), dist(elbow, wrist)))


def instrument(right, width, rail):
    if not all(isfinite(x) for x in (*right.p, right.yaw, width, rail)) or width <= 0 or not 0 <= rail <= OUT:
        raise ValueError('Invalid instrument or handle setting')
    root = (right @ RIGHT_GRIP) @ RIGHT_SOCKET.inverse()
    left = root @ Pose((width+rail, 0., -6.))
    return root, left, left @ LEFT_GRIP.inverse()


BASE_TARGET = instrument(BASE_RIGHT, LARGE[0], 0.)[2]


def measure(width, rail=0., *, right=BASE_RIGHT, track=True, guide=DOWN, previous=None):
    # Same evaluation order for the moving and frozen controls.
    right_arm = solve(RIGHT, right.p)
    right_wrist = Pose(right_arm['wrist'], right.yaw)
    root, handle, target = instrument(right_wrist, width, rail)
    goal = target if track else BASE_TARGET
    arm = solve(LEFT, goal.p, guide, previous)
    actual = Pose(arm['wrist'], goal.yaw)
    palm = actual @ LEFT_GRIP
    right_palm = right_wrist @ RIGHT_GRIP
    return dict(width=width, rail=rail, track=track, rightArm=right_arm, leftArm=arm,
                rightPlate=root.p, leftPlate=(root @ Pose((width,0.,0.))).p,
                rightHandle=(root @ RIGHT_SOCKET).p, leftHandle=handle.p,
                rightPalm=right_palm.p, leftPalm=palm.p, target=target.p, guide=guide,
                wristYaw=actual.yaw, targetYaw=target.yaw, handleYaw=handle.yaw,
                distance=dist(LEFT, target.p), wristGap=dist(actual.p, target.p),
                leftGap=dist(palm.p, handle.p), rightGap=dist(right_palm.p, (root @ RIGHT_SOCKET).p),
                orientationError=abs((palm.yaw-handle.yaw+180) % 360-180))


def cycle(size, rail=0., *, swap=False, track=True):
    """One 60 Hz close/open/close cycle. The matched swaps start with one large-pose sample."""
    prev = None
    if swap:
        first = measure(LARGE[0], track=track)
        prev = first['leftArm']['bend']
        yield first
    for frame in range(2*FPS+1):
        phase = pi*frame/FPS
        width = size[0] + (size[1]-size[0])*(1-cos(phase))/2
        # Only the matched D1/D6 pair uses the same small right-hand movement.
        right = BASE_RIGHT
        if swap:
            right = Pose(add(right.p, (0., sin(phase), 0.)), right.yaw + 2*sin(phase))
        row = measure(width, rail, right=right, track=track, previous=prev)
        yield row
        prev = row['leftArm']['bend']


def swivel():
    # D5 has a fixed wrist, axis and inner angle. Rotate the projected guide
    # toward +x, then retrace the same arc. Never start with a straight arm.
    axis = sub(BASE_TARGET.p, LEFT)
    axis = scale(axis, 1/hypot(*axis))
    outward = cross(axis, DOWN)
    for frame in range(2*FPS+1):
        angle = radians(50)*(1-cos(pi*frame/FPS))/2
        guide = add(scale(DOWN, cos(angle)), scale(outward, sin(angle)))
        yield measure(LARGE[0], guide=guide)


def slide_frames(distances):
    prev = None
    for rail in distances:
        row = measure(LARGE[1], rail, previous=prev)
        yield row
        prev = row['leftArm']['bend']


def trials():
    """Paired comparisons share a frame clock. Rail slides keep both plates fixed."""
    slide = [OUT*(1-cos(pi*i/FPS))/2 for i in range(FPS+1)]
    return {
        'D1': dict(swap=list(cycle(SMALL, swap=True, track=False))),
        'D2': dict(mark=[measure(SMALL[0], track=False)]),
        'D3': dict(compare=[measure(w, track=False) for w in (SMALL[0], LARGE[0])]),
        'D4': dict(play=list(cycle(LARGE))),
        'D5': dict(bend=list(swivel())),
        'D6': dict(swap=list(cycle(SMALL, swap=True))),
        'D7': dict(slide=list(slide_frames(slide)), play=list(cycle(LARGE, OUT))),
        'D8': dict(slide=list(slide_frames(reversed(slide))), play=list(cycle(LARGE))),
    }


def summary():
    draft = json.loads(PLAN.read_bytes())
    digest = sha256(LEAD.read_bytes()).hexdigest()
    lead = json.loads(LEAD.read_bytes())
    if (draft['n'] != 111 or lead['n'] != 111 or lead['code'] != 'B60'
            or draft['candidateFile'] != 'trials/111-lead.json' or draft['study'] != digest):
        raise ValueError('Check the concertina study before use')
    demos = trials()
    planned = {e['shot']:e['cues'] for e in draft['experiments']}
    if set(planned) != set(demos):
        raise ValueError('Demo list changed')
    report = {}
    for i, (shot, groups) in enumerate(demos.items()):
        lo, hi = CUES[i]
        cues = [line['id'] for line in draft['lines'] if line['shot'] == shot]
        if cues != planned[shot] or cues != list(range(lo, hi+1)):
            raise ValueError('Recheck dialogue for '+shot)
        report[shot] = dict(cues=cues)
        for name, rows in groups.items():
            angles = [r['leftArm']['elbowDegrees'] for r in rows]
            report[shot][name] = dict(samples=len(rows),
                minAngle=min(angles), maxAngle=max(angles),
                maxWristGap=max(r['wristGap'] for r in rows),
                maxLeftGap=max(r['leftGap'] for r in rows),
                maxRightGap=max(r['rightGap'] for r in rows),
                maxYawError=max(r['orientationError'] for r in rows))
    return dict(units='cm, degrees', fps=FPS, plan=sha256(PLAN.read_bytes()).hexdigest(),
                lead=digest, cpuOnly=True, assetFitChecked=False, gameFootageReviewed=False,
                shots=report)


if __name__ == '__main__':
    print(json.dumps(summary(), indent=2, allow_nan=False))
