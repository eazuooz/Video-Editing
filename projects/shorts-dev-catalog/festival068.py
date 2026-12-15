"""A numbered light festival. Reordering is a calculation on slots only."""
from random import Random


class Roster:
    def __init__(self, labels):
        self.labels = list(labels)
        self.slots = {name: i for i, name in enumerate(self.labels)}
        if len(self.slots) != len(self.labels):
            raise ValueError("repeated label")

    def add(self, label):
        if label in self.slots:
            raise ValueError("already in use")
        self.slots[label] = len(self.labels)
        self.labels.append(label)

    def remove(self, label):
        pos = self.slots.pop(label)
        last = self.labels.pop()
        if pos == len(self.labels):
            return None
        self.labels[pos] = last
        self.slots[last] = pos
        return last

    def snapshot(self):
        return tuple(self.labels)


def independent_coins(n, seed):
    rng = Random(seed)
    return [bool(rng.getrandbits(1)) for _ in range(n)]


def shuffled_slots(n, seed):
    """Count exchanges separately from choices including keep-in-place."""
    rng = Random(seed)
    slots = list(range(n))
    edits = []
    for i in range(n-1, 0, -1):
        j = rng.randrange(i + 1)
        if i != j:
            slots[i], slots[j] = slots[j], slots[i]
            edits.append((i,j))
    return slots, edits


def width(n):
    if n not in (16,4096):
        raise ValueError("use a 4 by 4 or 64 by 64 board")
    return 4 if n == 16 else 64


def offset(col, step, side):
    # A small classroom example, no security or shuffle-quality guarantee.
    return (col*col + (step + 1)*col + 3*step + 1) % side


def route(slot, n):
    """(row, col) -> (col, row + shift mod side), then read row-major."""
    if not 0 <= slot < n:
        raise IndexError(slot)
    side = width(n)
    row, col = divmod(slot, side)
    path = [(row, col)]
    for step in range(4):
        row, col = col, (row + offset(col, step, side)) % side
        path.append((row,col))
    return path


def original(rank, n):
    if not 0 <= rank < n:
        raise IndexError(rank)
    side = width(n)
    row, col = divmod(rank, side)
    for step in reversed(range(4)):
        row, col = (col - offset(row, step, side)) % side, row
    return row * side + col


def rank_of(slot, n):
    row, col = route(slot, n)[-1]
    return row * width(n) + col


def lit(slot, n, flip=False):
    """One shared fair coin can pick either half. Groups are correlated."""
    return (rank_of(slot, n) < n // 2) != flip
