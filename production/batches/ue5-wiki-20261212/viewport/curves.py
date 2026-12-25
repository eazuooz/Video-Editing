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


def frame(i, rate=1., offset=0., length=100):
    """The frame of the sequence that picture i of a film shows, when it runs in a loop."""
    return (offset + rate * i * FPS / 60) % length
