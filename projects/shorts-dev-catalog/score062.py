"""Animations for the mail route. Map distances are in square tiles."""
from math import radians
from delivery_map062 import affine, row

SCENES = [(3,8),(9,12),(15,19),(20,25),(26,32),(35,43),(44,50),(53,59),(60,65),(68,74)]
VIEWS = {i:j for j,(first,last) in enumerate(SCENES,1) for i in range(first,last+1)}
ENDS = {b for _,b in SCENES}
GAME = set(range(1,77))-set(VIEWS)
CLOCK = set()
DYNAMIC = {4,5,6,7,8,9,10,11,16,18,19,21,23,24,26,28,29,36,37,40,41,42,43,45,47,48,49,53,54,55,60,61,62,64,65,69,71,72,73,74}
TICKS = {i:64 if i in DYNAMIC else 34 for i in VIEWS}


def span(i):
    return 0, TICKS[i]


def ease(t):
    v = max(0., min(1., t))
    return v*v*(3.-2.*v)


def progress(i, start, u):
    return ease(i-start+u)


def tile(i,u):
    # The corner starts at (1,1). The shift precedes the scale, turn and shear.
    shift = (.5*progress(i,23,u),.5*progress(i,24,u))
    sx = 1 + progress(i,26,u)
    angle = radians(28)*progress(i,28,u)
    shear = .52*progress(i,29,u)
    # Apply the horizontal slide before rotation. Keep both lower corners fixed.
    corners = [(0,0),(1,0),(1,1),(0,1)]
    result = []
    for x,y in corners:
        p = affine(x-.5,y-.5,scale=(sx,1.),skew=shear,angle=angle)
        slide = affine(.5*shear,0,angle=angle)
        result.extend(a+b+c+d for a,b,c,d in zip(p,slide,shift,(1.5,1.5)))
    return result


def pose(i,tick):
    if i not in TICKS or not 0 <= tick <= TICKS[i]:
        raise ValueError((i,tick))
    view = VIEWS[i]
    u = tick/TICKS[i]
    done = ease(u)
    at = lambda start: progress(i,start,u)
    travel = 0.
    heading = 0.
    scale = 1.
    sweep = 0.
    height = 0.
    near = 0.
    far = 0.
    ink = 0.
    pitch = 90.
    if view <= 2:
        travel = 7*ease((i-6+u)/2)
        scale = 1-.4*at(11)
        pitch = 60+30*at(5)
    if view == 3:
        height = at(16)*(1-at(18))
        pitch = 90-44*height
    if view == 6:
        heading = 18*at(36)-30*at(37)
        sweep = at(42)+5*at(43)
    if view in (7,8,9):
        near,far = at(48),at(55)
        ink = ease((i-60+u)/3)
        heading = 16*at(64)-28*at(65)
        if i==45:
            heading = 28*ease(2*u)*(1-ease(2*u-1))
            scale = 1+.7*ease(2*u)*(1-ease(2*u-1))
    if view == 10:
        height = 1-at(69)
        if i<=70:
            pitch = 37+53*at(69)
        if i>=73:
            height = at(74)
            pitch = 90-40*at(73)
        heading = 15*at(72)*(1-at(73))
    # Independent oracle for two projected scanlines. Intermediate values are not timings.
    def ends(y):
        strip = row(y,heading=radians(heading))
        return [*strip.at(0),*strip.at(1)]
    return dict(id=i,view=view,tick=tick,u=u,t=done,travel=travel,heading=heading,
                scale=scale,sweep=sweep,near=near,far=far,ink=ink,height=height,pitch=pitch,
                corners=tile(i,u) if 4<=view<=5 else [],
                nearRow=ends(1.),farRow=ends(.5))


def testposes():
    for i,last in TICKS.items():
        marks={0,last//4,last//2,3*last//4,last}
        if i in DYNAMIC:
            marks.update(range(0,last,8))
        for tick in sorted(marks):
            yield pose(i,tick)
