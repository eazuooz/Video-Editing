"""Kitchen actions for a small independent slot demonstration, in integer floor tiles."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Fixture:
    center: tuple[int, int]
    turns: int
    action: str
    change: tuple[int, int]   # food carried, rest recovered

    @property
    def stand(self):
        x, z = self.center
        dx, dz = [(0, -1), (1, 0), (0, 1), (-1, 0)][self.turns % 4]
        return (x + dx, z + dz)

    @property
    def heading(self):
        return tuple(c-s for c, s in zip(self.center, self.stand))


@dataclass(frozen=True)
class Resident:
    tile: tuple[int, int]
    facing: tuple[int, int] = (0, 1)
    food: int = 0
    rest: int = 0


@dataclass(frozen=True)
class Step:
    phase: str
    state: Resident


def use(item, actor, occupied=()):
    """Run the same three steps for any fixture that uses the supported gestures.

    Paths are deliberately clear in the experiment. Only the destination and
    the availability of the animation are checked, not a navigation system.
    """
    if item.action not in ('reach', 'prepare', 'sit'):
        raise ValueError('Missing gesture')
    if item.stand in occupied or actor.food + item.change[0] < 0:
        return (Step('unavailable', actor),)
    at = Resident(item.stand, item.heading, actor.food, actor.rest)
    after = Resident(at.tile, at.facing, at.food + item.change[0], at.rest + item.change[1])
    return (Step('walk', at), Step(item.action, at), Step('finish', after))


FRIDGE = Fixture((1, 1), 0, 'reach', (1, 0))
COUNTER = Fixture((-1, 1), 0, 'prepare', (-1, 0))
SEAT = Fixture((-2, -1), 1, 'sit', (0, 2))
START = Resident((3, -1))
