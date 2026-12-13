"""Unprojected section guides for 029. The Unity view uses the same positions and intersections.
The lower arm of the hair guide swings independently. The curve demonstration interpolates
between two constructions for teaching, without claiming to simulate a strand solver.
"""
from math import sin, cos, hypot, sqrt, pi
from contact029 import coarse, wrapped, center, radius, gap, clearance

def ease(t):
    t=max(0.,min(1.,t))
    return t*t*(3-2*t)

def blend(a,b,w):
    return tuple(x+(y-x)*w for x,y in zip(a,b,strict=True))

def refine(path):
    assert len(path)==3
    return [blend(a,b,j/20) for a,b in zip(path,path[1:]) for j in range(20)]+path[-1:]

def path_at(line,t):
    """Return a section in model units, x towards the shoulder and y down."""
    assert line in (*range(9,21),28,29) and 0<=t<=1
    if line==9:
        # The joint nearest the root stops before the swinging end.
        a=-.4*ease(t*1.7)
        b=-.4*ease((t-.26)*1.5)+.18*sin(2*pi*t)
        joint=5*sin(a),5*cos(a)
        return [(0.,0.),joint,(joint[0]+5*sin(b),joint[1]+5*cos(b))]
    if line==10:
        return coarse(10.,-.4+.4*ease(t*2)*ease(2-2*t))
    if line==11:
        return coarse(10.+15.*ease(t*2),-.4+.4*ease(2*t-1))
    if line==12:
        return coarse(25.,0.)
    tip=coarse(25.,0.,True)
    if line==13:
        start=coarse(25.,0.)
        return start[:2]+[blend(start[2],tip[2],ease(t*1.6))]
    if line==14:
        return tip
    if line==15:
        return refine(tip)
    if line==16:
        return [blend(a,b,ease(t*1.4)) for a,b in zip(refine(tip),wrapped(25.,0.),strict=True)]
    turn=.20*ease(t*1.4) if line==28 else .20 if line==29 else 0.
    return wrapped(25.,turn)

def portions(path):
    """Split at both intersections. Endpoints alone are insufficient."""
    for a,b in zip(path,path[1:]):
        dx,dy=b[0]-a[0],b[1]-a[1]
        ox,oy=a[0]-center[0],a[1]-center[1]
        length2=dx*dx+dy*dy
        assert length2>1e-10
        dot=ox*dx+oy*dy
        det=dot*dot-length2*(ox*ox+oy*oy-radius**2)
        cuts=[0.,1.]
        if det>0:
            cuts[1:1]=[v for v in ((-dot-sqrt(det))/length2,(-dot+sqrt(det))/length2)
                       if 1.e-7<v<1.-1.e-7]
        for low,high in zip(cuts,cuts[1:]):
            inside=gap(blend(a,b,(low+high)/2))<0
            yield blend(a,b,low),blend(a,b,high),inside

def pose(line,t):
    path=path_at(line,t)
    entries=[]
    for a,b,inside in portions(path):
        entries.append(dict(ax=a[0],ay=a[1],bx=b[0],by=b[1],occluded=inside))
    # The entry tangent stays put. It is the release point on the shoulder that moves.
    exitAngle=.20*ease(t*1.4) if line==28 else .20 if line==29 else 0.
    return dict(id=line,t=t,segments=entries,points=[dict(x=x,y=y) for x,y in path],
                exitX=center[0]-radius*cos(exitAngle),exitY=center[1]+radius*sin(exitAngle),
                tip=gap(path[-1]),nearest=min(clearance(a,b) for a,b in zip(path,path[1:])))

def check():
    # Independently check an outside-to-outside chord, a tangent and a miss.
    for x,answer in [(7.,[False,True,False]),(-3.,[False]),(-4.,[False])]:
        assert [p[2] for p in portions([(x,0.),(x,40.)])]==answer
    for i in range(9,20):
        a=path_at(i,1.)
        if i==14:a=refine(a)
        b=path_at(i+1,0.)
        assert max(hypot(x-u,y-v) for (x,y),(u,v) in zip(a,b,strict=True))<1.e-6
    assert path_at(28,1.)==path_at(29,0.)
    assert pose(28,1.)['exitY']-pose(28,0.)['exitY']>1.98
    # Compare each phase of the short rotation with the long rotation.
    for frame in range(61):
        a=path_at(10,frame/120)
        b=path_at(11,.5+frame/120)
        assert all(hypot(x*2.5-u,y*2.5-v)<1e-7 for (x,y),(u,v) in zip(a,b,strict=True))
    phases=[]
    for i in (*range(9,21),28,29):
        frames=[]
        for j in range(121):
            path=path_at(i,j/120)
            parts=list(portions(path))
            nearest=min(clearance(a,b) for a,b in zip(path,path[1:]))
            assert (nearest<0)==any(mark for a,b,mark in parts)
            length=sum(hypot(b[0]-a[0],b[1]-a[1]) for a,b in zip(path,path[1:]))
            assert abs(length-sum(hypot(b[0]-a[0],b[1]-a[1]) for a,b,_ in parts))<1.e-6
            for a,b,inside in parts:
                # Interior probes after each analytically located crossing
                for k in (.01,.25,.75,.99):
                    assert (gap(blend(a,b,k))<0)==inside
            frames.append(nearest)
        if i in (9,10) or i>=17:assert min(frames)>0
        if i in (12,13,14,15):assert max(frames)<0
        phases.append(dict(cue=i,first=round(frames[0],6),last=round(frames[-1],6),
                           blockedSamples=sum(x<0 for x in frames)))
    assert abs(pose(14,1.)['tip'])<1.e-9
    return phases
if __name__=='__main__':
    print(check())
