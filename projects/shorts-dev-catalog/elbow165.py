"""Original two-link sleeve on a sliding rig stand. Centimetres, +X right, +Y up, +Z front.

The designer fixes the joint lengths, controls, bind mesh and weights. An actor
can time those same controls differently. Only the 'bad' comparison changes
one weight pair. No particular game, cloth solver or anatomy is modelled.
"""
from math import acos, cos, degrees, dist, pi, radians, sin

HZ, END = 60, 60
CASES = ('lift', 'pin', 'reach', 'bend', 'bad', 'pause')
LINK, RADIUS, STEP = 40, 10, 10
SIDES, RINGS = 8, 9
TARGET = (80, 0, 0)
# The +Y and -Y points across the elbow, and the longitudinal cuff edge.
SEAM = (4*SIDES, 4*SIDES+4)
EDGE = (7*SIDES+4, 8*SIDES+4)


def _bind(ring, side):
    a = side*2*pi/SIDES
    return (ring*STEP, round(RADIUS*cos(a), 12), round(RADIUS*sin(a), 12))


BIND = tuple(_bind(i,j) for i in range(RINGS) for j in range(SIDES))
# No end caps. Vertex indices and connectivity are the same in every comparison.
FACES = tuple(tri for i in range(RINGS-1) for j in range(SIDES)
              for a,b in [(i*SIDES+j, i*SIDES+(j+1)%SIDES)]
              for tri in ((a,b,b+SIDES), (a,b+SIDES,a+SIDES)))
# Forearm fraction. Its complement is the upper-arm fraction.
LOWER = tuple(max(0., min(1., (x-20)/40)) for x,_,_ in BIND)


def _ease(t):
    return t*t*(3-2*t)


def _controls(case, tick):
    u = _ease(tick/END)
    if case in ('pin','reach'):
        # Equal links, a horizontal target and the elbow-down branch. Clamp
        # unreachable targets instead of changing either link's length.
        shift = 16*u*u if case=='pin' else -10*u
        half = min(1., (TARGET[0]-shift)/(2*LINK))
        a = degrees(acos(half))
        return shift, -a, 2*a
    if case=='lift':
        return 0., 90*u, 0.
    if case=='pause':
        u = _ease(max(0., (tick-30)/30))
    return 0., 0., 90*u


def _matrix(centre, angle):
    c,s = cos(radians(angle)), sin(radians(angle))

    def transform(x,y,z):
        return [centre[0]+x*c-y*s, centre[1]+x*s+y*c, z]
    return transform


def frame(case, tick):
    """One seekable 60 Hz pose. Angles are parent-relative, in degrees.

    Transform each bind vertex from each bone's rest frame before blending
    its two positions. The forearm pivot in the bind pose is (40, 0, 0).
    """
    if case not in CASES or type(tick)!=int or not 0<=tick<=END:
        raise ValueError('Expected a sleeve test and an integer tick in 0..60')
    shift, lift, bend = _controls(case,tick)
    shoulder = [shift,0.,0.]
    upper = _matrix(shoulder,lift)
    elbow = upper(LINK,0,0)
    fore = _matrix(elbow,lift+bend)
    hand = fore(LINK,0,0)
    target = list(TARGET) if case in ('pin','reach') else None
    weights = list(LOWER)
    if case=='bad':
        weights[EDGE[1]] = 0.
    skin = []
    for (x,y,z),w in zip(BIND,weights,strict=True):
        a,b = upper(x,y,z), fore(x-LINK,y,z)
        skin.append([(1-w)*p+w*q for p,q in zip(a,b,strict=True)])
    return dict(case=case,tick=tick,shoulder=shoulder,elbow=elbow,hand=hand,
                lift=lift,bend=bend,target=target,miss=dist(hand,target) if target else None,
                lowerWeights=weights,vertices=skin,
                seamSpan=dist(skin[SEAM[0]],skin[SEAM[1]]),
                cuffEdge=dist(skin[EDGE[0]],skin[EDGE[1]]))


def report():
    """JSON evidence. Edge stretch describes an intact triangle, not a topological tear."""
    lift,pin,reach,bend,bad,pause = (frame(case,END) for case in CASES)
    def xyz(point):
        return [round(value,9) for value in point]
    return dict(hz=HZ,end=END,unit='cm',link=LINK,vertices=len(BIND),triangles=len(FACES),
                lift=dict(elbow=xyz(lift['elbow']),hand=xyz(lift['hand'])),
                pin=dict(shoulder=xyz(pin['shoulder']),elbow=xyz(pin['elbow']),
                         hand=xyz(pin['hand']),target=pin['target'],miss=round(pin['miss'],9)),
                reach=dict(shoulder=xyz(reach['shoulder']),hand=xyz(reach['hand']),
                           target=reach['target'],miss=reach['miss']),
                seam=dict(ids=list(SEAM),forearmFractions=list(LOWER[::SIDES]),
                          rest=2*RADIUS,bent=round(bend['seamSpan'],6),
                          bentEnds=[xyz(bend['vertices'][n]) for n in SEAM]),
                cuff=dict(ids=list(EDGE),changed=EDGE[1],lowerBefore=LOWER[EDGE[1]],
                          lowerAfter=bad['lowerWeights'][EDGE[1]],
                          correct=[xyz(bend['vertices'][n]) for n in EDGE],
                          incorrect=[xyz(bad['vertices'][n]) for n in EDGE],
                          normalEdge=round(bend['cuffEdge'],6),wrongEdge=round(bad['cuffEdge'],6)),
                performance=dict(atTick=30,bendDegrees=frame('bend',30)['bend'],
                                 pauseDegrees=frame('pause',30)['bend'],
                                 sameEnd=xyz(bend['hand'])==xyz(pause['hand'])))
