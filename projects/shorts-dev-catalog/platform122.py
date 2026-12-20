"""Deterministic work-budget model behind the train demonstration, not a profiler trace."""
from fractions import Fraction

FRAME_MS = Fraction(1000, 60)
DISTANCES = (11, 9, 11, 9, 11, 9, 11, 13)


def prepare(limit, *, first_mesh=False, early=False):
    if type(limit) is not int or not 1 <= limit <= 6 or (early and not first_mesh):
        raise ValueError("Use one to six placements and preload only when a mesh is needed")
    rows = []
    for step, start in enumerate(range(0, 6, limit)):
        placed = list(range(start, min(6, start + limit)))
        mesh = 7 if first_mesh and not early and step == 0 else 0
        cost = 12 + 2 * len(placed) + mesh
        rows.append(dict(frame=step, placed=placed, built=start + len(placed),
                         mesh=mesh, ms=cost, late=cost > FRAME_MS))
    if early:
        rows.insert(0, dict(frame=-1, placed=[], built=0, mesh=7, ms=8 + 7, late=15 > FRAME_MS))
    return rows


def approach(off, distances=DISTANCES):
    if off < 10:
        raise ValueError("The release threshold must not be nearer than the entry threshold")
    rows = []
    active = False
    for distance in distances:
        if distance < 0:
            raise ValueError("Distance must be nonnegative")
        prior = active
        if distance <= 10:
            active = True
        elif distance > off:
            active = False
        rows.append(dict(distance=distance, active=active, changed=prior != active))
    return rows


def grove(reuse):
    # Show one stand at a time. Each return takes place after the old stand leaves view.
    spare = []
    rows = []
    created = 0
    for visit in range(4):
        ids = []
        for slot in range(6):
            if spare:
                ident = spare.pop()
            else:
                ident = created
                created += 1
            ids.append(ident)
        rows.append(dict(visit=visit, ids=ids, created=created, reused=(visit+1)*6-created))
        if reuse:
            spare.extend(reversed(ids))
    return rows


def passage(hidden, needed=6, early=0):
    """One discrete update per step inside cover. Reveal after the last covered step."""
    if min(hidden, needed) < 1 or not all(type(v) is int for v in (hidden, needed, early)) or not 0 <= early < needed:
        raise ValueError("Use positive whole model steps")
    return [dict(tick=t, underCover=0 < t <= hidden, completed=min(needed, t + early, hidden + early),
                 showNext=t > hidden and hidden + early >= needed,
                 missingAtExit=max(0, needed-hidden-early) if t > hidden else 0)
            for t in range(-early, hidden+2)]


def report():
    return dict(clock="Assumed ms, 60 frames per second. No measured I/O, memory or game costs.",
                allAtOnce=prepare(6), spread=prepare(2),
                cold=prepare(2, first_mesh=True), warm=prepare(2, first_mesh=True, early=True),
                singleLine=approach(10), twoLines=approach(12),
                destroy=grove(False), reuse=grove(True), long=passage(8), short=passage(4), corrected=passage(4, early=2))
