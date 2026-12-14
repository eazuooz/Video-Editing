"""Four positions for teaching deterministic draws, independent of game code."""
from dataclasses import dataclass

PRIZES = ('apple', 'gem', 'pearl', 'crown')


def step(state):
    if type(state) is not int or state not in range(1, 5):
        raise ValueError('Start on one of four positions')
    return state * 2 % 5


@dataclass(frozen=True)
class Draw:
    who: str
    before: int
    after: int
    prize: str


def trace(seed, order, *, split=False, prizes=PRIZES):
    step(seed)
    if len(prizes) != 4 or len(set(prizes)) != 4:
        raise ValueError('The four slots must have distinct contents')
    state = {'chest': seed, 'sparkle': seed}
    out = []
    for who in order:
        if who not in state:
            raise ValueError(who)
        line = who if split else 'chest'
        start = state[line]
        state[line] = n = step(start)
        out.append(Draw(who, start, n, prizes[n - 1] if who == 'chest' else 'sparkle'))
    return out
