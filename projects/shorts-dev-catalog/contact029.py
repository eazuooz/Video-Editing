"""Side view of a lock of hair in local shoulder coordinates. A geometry lesson, not a game solver."""
from math import atan2, acos, cos, sin, hypot, pi, sqrt

center = (7., 22.)
radius = 10.
root = (0., 0.)


def gap(point):
    return hypot(point[0]-center[0], point[1]-center[1]) - radius


def clearance(a, b):
    """Signed distance to the complete segment, including its two ends."""
    dx, dy = b[0]-a[0], b[1]-a[1]
    projection = ((center[0]-a[0])*dx + (center[1]-a[1])*dy)/(dx*dx+dy*dy)
    t = min(1., max(0., projection))
    return gap((a[0]+t*dx, a[1]+t*dy))


def coarse(length, angle, correct=False):
    def strand(s):
        return (s*sin(angle), s*cos(angle))
    tip = strand(length)
    if correct and gap(tip) < 0:
        scale = radius / (radius + gap(tip))
        tip = tuple(c+(p-c)*scale for p,c in zip(tip,center))
    return [root, strand(length/2), tip]


def wrapped(length, turn, pieces=40):
    """A straight tangent, a circular contact arc and a free tip.
    turn is the exit angle beyond the leftmost point, in radians.
    The small clearance accounts for the chords between rendered samples.
    """
    step = length/pieces
    cover = sqrt(radius**2 + (step/2)**2) + .001
    approach = sqrt(hypot(*center)**2 - cover**2)
    begin = atan2(-center[1],-center[0]) - acos(cover/hypot(*center))
    end = -pi-turn
    arc = (begin-end)*cover
    assert arc >= 0 and approach+arc <= length
    def contact(theta):
        return center[0]+cover*cos(theta), center[1]+cover*sin(theta)
    def at(s):
        if s <= approach:
            return tuple(x*s/approach for x in contact(begin))
        if s <= approach+arc:
            return contact(begin-(s-approach)/cover)
        x,y = contact(end)
        rest = s-approach-arc
        return x+rest*sin(end), y-rest*cos(end)
    return [at(i*step) for i in range(pieces+1)]


def test():
    short = coarse(10.,0.)
    long = coarse(25.,0.)
    fixed = coarse(25.,0.,True)
    def closest(path):
        return min(clearance(a,b) for a,b in zip(path,path[1:]))
    assert closest(short)>0 and closest(long)==-3.
    assert abs(gap(fixed[-1]))<1.e-10 and closest(fixed)<0
    # Check contact and length across the whole range of exit angles.
    minimum = radius
    for frame in range(121):
        path = wrapped(25., .20*frame/120)
        assert path[0]==root and len(path)==41
        length = sum(hypot(x-u,y-v) for (x,y),(u,v) in zip(path,path[1:]))
        assert abs(length-25.)<.002
        minimum = min(minimum,closest(path))
    assert minimum > 0
    return dict(short=closest(short),long=closest(long),tipOnly=closest(fixed),tipGap=gap(fixed[-1]),wrappedMin=minimum,angles=121)


if __name__=='__main__':
    print(test())
