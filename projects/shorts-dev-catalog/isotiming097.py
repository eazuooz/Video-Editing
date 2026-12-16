"""Keep the decoder's millisecond timestamps. One source frame per 60 Hz edit frame."""
from bisect import bisect_left
from series import Q, read, sha

SCALE = 1000
TOTAL = 59193
survey = Q/'097/overview-f351042ef371e4a9/times.json'
if sha(survey) != '769f2391317ee613937d28d654d452cd95570a762f883bed9e423d175aaa8438':
    raise ValueError('Unexpected source timeline')
PTS = tuple(read(survey)['original'])
if (len(PTS) != TOTAL or PTS[0] != 0 or PTS[-1] != 986533 or
    any(b-a not in (16,17) for a,b in zip(PTS,PTS[1:])) or
    any(abs(3*p-50*i)>3 for i,p in enumerate(PTS))):
    raise ValueError('Incomplete or irregular source')


def stamp(index):
    if type(index) is not int or not 0 <= index < TOTAL:
        raise ValueError('Source frame outside timeline')
    return PTS[index]


def ticks(count):
    if type(count) is not int or not 0 < count <= TOTAL:
        raise ValueError('Bad source count')
    return count


def expand(pts):
    ticks(len(pts))
    if any(type(p) is not int for p in pts):
        raise ValueError('Expected integer timestamps')
    start = bisect_left(PTS, pts[0])
    if tuple(pts) != PTS[start:start+len(pts)]:
        raise ValueError('Missing, duplicate, reordered or invented timestamps')
    return list(pts)


def validate(pts, frames):
    if list(frames) != expand(pts):
        raise ValueError('Incorrect mapping to 60 Hz')
