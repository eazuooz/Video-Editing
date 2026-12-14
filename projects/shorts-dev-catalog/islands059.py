"""A paper checkpoint for the island experiment. Only two fields persist."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Trip:
    island: int
    apples: int
    spot: str
    ore: int


def note(trip: Trip, stamp: int) -> str:
    """Stamp 1 and 2 distinguish two slips for the same cargo."""
    digits = (trip.island, trip.apples, stamp)
    if not all(type(x) is int for x in digits):
        raise ValueError("Whole digits only")
    if not (1 <= trip.island <= 5 and 0 <= trip.apples <= 9 and stamp in (1, 2)):
        raise ValueError("Outside the island experiment")
    return ''.join(map(str, digits)) + str(sum(digits) % 10)


def resume(slip: str) -> Trip:
    """An island has a fixed pier. The mine position and ore were not recorded."""
    if not isinstance(slip, str) or len(slip) != 4 or not slip.isascii() or not slip.isdecimal():
        raise ValueError("Expected four decimal digits")
    island, apples, stamp, last = map(int, slip)
    if (island + apples + stamp) % 10 != last:
        raise ValueError("Check the copied digits")
    trip = Trip(island, apples, 'pier', 0)
    if note(trip, stamp) != slip:
        raise ValueError("Invalid checkpoint")
    return trip
