"""Five sampled steering directions can describe a route or a row of lamps."""
from dataclasses import dataclass

SIGN = ('LLRLL', 'LLLRL', 'RRRRR', 'LLLRL', 'LLRLL')
EARLY = 'LRLLL'
DELAYED = SIGN[0]
DIM = -1  # A lamp that has not yet received its sample.


@dataclass(frozen=True)
class Board:
    elapsed: int
    lane: int
    route: tuple[int, ...]
    lamps: tuple[int, ...]


def read_row(row: str, elapsed: int) -> Board:
    """Each beat moves forward one tile, with a single left or right offset."""
    if len(row) != 5 or set(row) - {'L', 'R'}:
        raise ValueError('Five directions are required.')
    if type(elapsed) is not int or not 0 <= elapsed <= len(row):
        raise ValueError('Use a whole beat in the range 0 through 5.')
    lane = 0
    route = [lane]
    lamps = [DIM] * len(row)
    for col, direction in enumerate(row[:elapsed]):
        lane += 1 if direction == 'R' else -1
        route.append(lane)
        lamps[col] = int(direction == 'R')
    return Board(elapsed, lane, tuple(route), tuple(lamps))


def read_sign(elapsed: int, together: bool):
    """Use either five input rows per beat or just one sample per beat."""
    duration = 5 if together else 25
    if type(elapsed) is not int or not 0 <= elapsed <= duration:
        raise ValueError('Beat outside display time.')
    return tuple(read_row(row, elapsed if together else min(max(elapsed-5*j, 0),5)).lamps
                 for j, row in enumerate(SIGN))
