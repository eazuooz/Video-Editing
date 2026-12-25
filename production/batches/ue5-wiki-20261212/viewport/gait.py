"""The two motions of lesson 5.3 as the engine evaluates them, and the timetable that plays them.

gait.json is written by `body bones` of Stage.cpp and cut down by `keep()`: places of the joints in the space of the mesh for every
sixtieth of a second of Tutorial_Walk_Fwd and Tutorial_Idle, the rest pose, and which way the axes of the bones point in it.
Units: cm and seconds. The mesh looks along +Y; turned by -90 degrees it looks along +X.
"""
import functools, json, math
from pathlib import Path

FILE = Path(__file__).with_name('gait.json')
SIDES = ('_l', '_r')
LIMBS = [('pelvis', 'spine_01'), ('spine_01', 'spine_02'), ('spine_02', 'spine_03'), ('spine_03', 'neck_01'), ('neck_01', 'head')] + [
    (a + s, b + s) for s in SIDES for a, b in (('clavicle', 'upperarm'), ('upperarm', 'lowerarm'), ('lowerarm', 'hand'), ('thigh', 'calf'), ('calf', 'foot'), ('foot', 'ball'))] + [
    (a, b + s) for s in SIDES for a, b in (('spine_03', 'clavicle'), ('pelvis', 'thigh'))]
JOINTS = sorted({n for pair in LIMBS for n in pair})
UP, DOWN, TURN = 90., -90., -90.          # Character Z, Mesh Z, Mesh yaw of the lesson


def keep(folder):
    """Cut the files of the engine down to what the lesson draws."""
    out = {}
    for key in ('rest', 'walk', 'idle'):
        d = json.loads((Path(folder) / f'{key}.json').read_text('utf8'))
        names = [n for n, _ in d['bones']]
        pick = [names.index(n) for n in JOINTS]
        out[key] = dict(length=d['length'], root_motion=d['root_motion'], poses=[[[round(v, 1) for v in pose[i]] for i in pick] for pose in d['poses']])
        if key == 'rest':
            out['turns'] = {n: d['turns'][i] for n, i in zip(JOINTS, pick)}
    out['joints'] = JOINTS
    FILE.write_text(json.dumps(out, separators=(',', ':')), 'utf8', newline='\n')
    return out


@functools.cache
def data():
    return json.loads(FILE.read_text('utf8'))


def length(clip):
    return data()[clip]['length']


def pose(clip, seconds):
    """Joint -> place in the space of the mesh, between two pictures of the file."""
    poses = data()[clip]['poses']
    k = max(0., min(len(poses) - 1., seconds * 60))
    a, b, q = poses[int(k)], poses[min(len(poses) - 1, int(k) + 1)], k - int(k)
    return {n: tuple(u + (v - u) * q for u, v in zip(p, r)) for n, p, r in zip(data()['joints'], a, b)}


def rotate(q, v):
    """Turn a vector by a quaternion x, y, z, w."""
    x, y, z, w = q
    a, b, c = v
    t = 2 * (y * c - z * b), 2 * (z * a - x * c), 2 * (x * b - y * a)
    return a + w * t[0] + y * t[2] - z * t[1], b + w * t[1] + z * t[0] - x * t[2], c + w * t[2] + x * t[1] - y * t[0]


def times(p, q):
    (a, b, c, d), (e, f, g, h) = p, q
    return d * e + a * h + b * g - c * f, d * f - a * g + b * h + c * e, d * g + a * f - b * e + c * h, d * h - a * e - b * f - c * g


def turned(places, joint, axis, degrees, children):
    """The rest pose with one joint turned about its own axis (x, y or z of the bone, right-handed about it); the joints after it go along."""
    q = data()['turns'][joint]
    half = math.radians(degrees) / 2
    way = rotate(q, tuple(float(k == axis) for k in 'xyz'))
    full = (*(math.sin(half) * v for v in way), math.cos(half))
    o = places[joint]
    out = dict(places)
    for n in children:
        out[n] = tuple(u + v for u, v in zip(o, rotate(full, tuple(a - b for a, b in zip(places[n], o)))))
    return out


def standing(places, loc=(0., 0., 0.), yaw=TURN):
    """From the space of the mesh to the level."""
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    return {n: (loc[0] + x * c - y * s, loc[1] + x * s + y * c, loc[2] + z) for n, (x, y, z) in places.items()}


def bend(places, joints=('thigh_l', 'calf_l', 'foot_l')):
    """How far a joint is bent, in degrees: 0 is a straight leg or arm."""
    a, b, c = (places[n] for n in joints)
    u, v = [p - q for p, q in zip(b, a)], [p - q for p, q in zip(c, b)]
    return math.degrees(math.acos(max(-1., min(1., sum(p * q for p, q in zip(u, v)) / math.hypot(*u) / math.hypot(*v)))))


def smooth(q):
    q = max(0., min(1., q))
    return q * q * (3 - 2 * q)


def arm_turns(i):
    """Take 5.3-elbow, picture i: how far the elbow is bent and the shoulder raised, in degrees."""
    return 85. * smooth((i - 40) / 80), 24. * smooth((i - 330) / 90) - 48. * (smooth((i - 200) / 90) - smooth((i - 330) / 90))


def arm(i):
    """Places of the joints in that picture, in the space of the mesh."""
    elbow, shoulder = arm_turns(i)
    p = turned(pose('rest', 0), 'lowerarm_l', 'y', -elbow, ('hand_l',))
    return turned(p, 'upperarm_l', 'y', -shoulder, ('lowerarm_l', 'hand_l'))


def timetable(f):
    """Frame of MyLevelSequence2 (0-180): which file plays, and its second."""
    f %= 180
    return ('idle', f / 30) if f < 60 else ('walk', (f - 60) / 30)


def ahead(f, way=400., start=60.):
    """Location X with keys at 0, `start` and 180, linear."""
    f %= 180
    return way * max(0., f - start) / (180 - start)


def eased(f, way=400., start=60.):
    """The same keys without linear: slow at both keys."""
    q = max(0., f % 180 - start) / (180 - start)
    return way * (3 * q * q - 2 * q ** 3)


@functools.cache
def contacts():
    """When each foot stands on the floor: side -> [(first second, last second), ...] of one round, and the speed of the floor under it."""
    poses = data()['walk']['poses']
    names = data()['joints']
    out, speeds = {}, []
    for s in SIDES:
        i = names.index('ball' + s)
        low = min(p[i][2] for p in poses)
        down = [p[i][2] < low + 2.5 for p in poses]
        runs, k = [], 0
        while k < len(down):
            if down[k]:
                a = k
                while k + 1 < len(down) and down[k + 1]:
                    k += 1
                runs.append((a / 60, k / 60))
            k += 1
        if runs[0][0] == 0 and runs[-1][1] >= length('walk') - .03:          # the round ends in the middle of a stance
            runs = runs[1:-1] + [(runs[-1][0], length('walk') + runs[0][1])]
        out[s] = runs
        for a, b in zip(range(len(poses) - 1), range(1, len(poses))):
            if down[a] and down[b]:
                speeds.append((poses[a][i][1] - poses[b][i][1]) * 60)          # the mesh looks along +Y, the foot on the floor goes to -Y
    speeds.sort()
    return out, speeds[len(speeds) // 2]


def pace():
    """Speed at which the foot on the floor moves back, in cm a second: the body has to go forward as fast."""
    return contacts()[1]


WAY, LONG = 400., 1000.                   # the first try of the lesson, and too far
FIT = 770.                                # four seconds at pace(), rounded to ten centimeters


def stance(second):
    """Which foot stands on the floor at this second of endless walking: (side, second it came down, second it leaves)."""
    n = length('walk')
    q, whole = second % n, second - second % n
    best = None
    for side, runs in contacts()[0].items():
        for a, b in runs:
            for shift in (-n, 0.):
                if a + shift <= q <= b + shift and (best is None or a + shift > best[1]):
                    best = side, a + shift, b + shift
    return None if best is None else (best[0], best[1] + whole, best[2] + whole)
