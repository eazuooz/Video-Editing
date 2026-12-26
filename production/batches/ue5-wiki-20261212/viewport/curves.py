"""Keys and what lies between them, computed as the Sequencer does (MovieSceneCurveChannelImpl.cpp of 5.8).

A key is (frame, value). Auto: the first and the last key are level, a key in between gets the slope from its left to its right
neighbour; a cubic runs from key to key. Linear: straight lines. User: the slopes are given. The films and the drawn graphs of
chapter 5 both use this file, so a cube and its line can't disagree.
"""
FPS = 30                                                 # frames of the sequence in a second; the films have 60 pictures a second
KEYS = ((0, 0.), (50, 500.), (100, 0.))
TURN = ((0, 0.), (100, 180.))


def slopes(keys):
    """What Auto gives each key: (arrive, leave)."""
    n = len(keys)
    s = [0. if i in (0, n - 1) else (keys[i + 1][1] - keys[i - 1][1]) / (keys[i + 1][0] - keys[i - 1][0]) for i in range(n)]
    return [(v, v) for v in s]


def at(f, keys=KEYS, how='auto'):
    """how: 'auto', 'linear' or a list of (arrive, leave) for every key."""
    if f <= keys[0][0]:
        return keys[0][1]
    if f >= keys[-1][0]:
        return keys[-1][1]
    k = max(i for i in range(len(keys) - 1) if keys[i][0] <= f)
    (a, x), (b, y) = keys[k], keys[k + 1]
    u = (f - a) / (b - a)
    if how == 'linear':
        return x + (y - x) * u
    s = slopes(keys) if how == 'auto' else how
    p, q = x + s[k][1] * (b - a) / 3, y - s[k + 1][0] * (b - a) / 3
    v = 1 - u
    return x * v ** 3 + 3 * p * u * v * v + 3 * q * u * u * v + y * u ** 3


STEEP = [(0., 25.), (0., 0.), (-25., 0.)]                # 33: the handles of the first and the last key raised
OVER = [(0., 0.), (20., 20.), (0., 0.)]                  # 34: the handle of the middle key tilted
CRASH = ((0, 0.), (50, 500.))                             # 47: slow at first, fastest at the wall
CRASHING = [(0., 0.), (25., 0.)]


LATE = ((0, 0.), (75, 500.), (100, 0.))                   # the middle key moved to the right
RISE = ((0, 50.), (50, 300.), (100, 50.))                 # Z of a ball that rests on the floor
JUMP = ((0, 50.), (15, 35.), (50, 300.), (85, 35.), (100, 50.))                    # the same, pressed flat just before and after
FLAT = ((0, 1.), (15, .7), (50, 1.1), (85, .7), (100, 1.))                         # Z of its scale
LIFT = ((0, 0.), (30, 0.), (90, 300.), (120, 300.), (180, 0.))                     # an elevator: wait, up, wait, down


LEVEL = [(0., 0.)] * 5                                    # every key of the ball made level


def bounce(f):
    """Z and scale of the ball; pressed flat it still touches the floor."""
    return at(f, JUMP, LEVEL), at(f, FLAT, LEVEL)


def frame(i, rate=1., offset=0., length=100):
    """The frame of the sequence that picture i of a film shows, when it runs in a loop."""
    return (offset + rate * i * FPS / 60) % length


# --- 5.2: colour, camera and cuts --------------------------------------------------------------------------------------------------

PARAMS = ((0, 1.), (50, 0.), (100, 1.)), ((0, 0.), (50, 1.), (100, 0.))              # Param1 = red, Param2 = green
BLUE_TOO = ((0, 1.), (50, 0.), (100, 1.))                                           # Param3 = blue, in the longer lesson
EARLY = ((0, 1.), (40, 0.), (100, 1.)), ((0, 0.), (40, 1.), (100, 0.))               # 23: the middle keys at 40
CAMERA = dict(x=((0, -500.), (50, 0.), (100, -500.)), y=((0, 0.), (50, 500.), (100, 0.)), yaw=((0, 0.), (50, -45.), (100, 0.)))
HIGH = (0., 0., 500.), (-30., 0., 0.)                                              # CameraActor2: location; pitch, yaw, roll
CUTS = 40, 60


def colour(f, keys=PARAMS):
    return at(f, keys[0]), at(f, keys[1]), 1.


def first(f, use=('x', 'y', 'yaw')):
    """Location and rotation of CameraActor in a frame; only the channels in `use` have keys."""
    v = {k: at(f, CAMERA[k]) if k in use else CAMERA[k][0][1] for k in CAMERA}
    return (v['x'], v['y'], 100.), (0., v['yaw'], 0.)


def wrong(f):
    """53: the cube with a wrong key: at the cut it is suddenly at 700 and slides back."""
    u = min(1., max(0., (f - 40) / 10))
    return 700. - 200. * u * u * (3 - 2 * u) if 40 <= f < 50 else at(f)


def mixed(i):
    """7, 16, 17: the three numbers in picture i of the film of one cube: pink, red goes out, green comes in; then red is 0 for a while."""
    u = lambda a: (lambda x: x * x * (3 - 2 * x))(min(1., max(0., (i - a) / 60)))
    if i < 300:
        return 1 - u(60), u(150), 1.
    return 0. if 420 <= i < 540 else 1., 0., 1.
