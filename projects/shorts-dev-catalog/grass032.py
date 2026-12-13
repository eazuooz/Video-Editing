"""A deterministic patch for the lesson. Counts are for the model, not Horizon or a profiler."""
from math import sin, cos, pi, isclose, hypot

def cull(x,z):
    # A camera at (0,1,0) looking along z. Grass clusters fit in half-metre boxes.
    lo,hi=x-.25,x+.25
    near,far=z-.25,z+.25
    if far<=0 or lo>far or hi< -far:return 'outside'
    if near>15:return 'distance'
    # A finite screen spans x=-1.4..1.4 at z=4, y=0..2. The eye is at y=1.
    # Skip only boxes whose entire projection is hidden by the screen.
    if near>4 and 4*max(abs(lo),abs(hi))<1.4*near:return 'blocked'
    return 'draw'

def blade(pairs):
    # Two vertices at each level, then one tip. The ground pair stays fixed.
    vertices=[];faces=[]
    for j in range(pairs):
        v=j/pairs
        for sign in [-1,1]:vertices.append((sign*.059*(1-v*v),v,0.))
        if j:
            i=2*j
            faces.extend([(i-2,i-1,i),(i,i-1,i+1)])
    n=len(vertices)
    vertices.append((0.,1.,0.))
    faces.append((n-2,n-1,n))
    return vertices,faces

def wind(p,phase):
    x,y,z=p
    return x+.225*y*y*sin(phase+.47*z),y,z

def panels():
    # Compare one view edge-on with three different azimuths.
    for angle in [0,pi/3,2*pi/3]:
        v=(cos(angle),sin(angle))
        yield [(v[0]*side,y,v[1]*side)for y in (0.,1.) for side in (-.5,.5)]

def test():
    plots=[(x,z,cull(x,z))for z in (2,5,8,11,14,17)for x in (-7,-5,-3,-1,1,3,5,7)]
    counts={k:sum(p[2]==k for p in plots) for k in ('outside','distance','blocked','draw')}
    assert sum(counts.values())==48 and min(counts.values())>0
    assert cull(2,2)=='draw' and cull(0,3)=='draw' and cull(0,5)=='blocked'
    assert cull(1.5,5)=='draw' and cull(4,15.25)=='blocked' and cull(7,15.25)=='draw'
    for n,expected in [(6,11),(2,3)]:
        verts,faces=blade(n)
        assert len(faces)==expected and all(0<=j<len(verts)for t in faces for j in t)
        for i in range(65):
            pts=[wind(p,pi*i/32)for p in verts]
            assert pts[:2]==verts[:2] and abs(pts[-1][0])<=.225
            for a,b,c in faces:
                (x0,y0,_),(x1,y1,_),(x2,y2,_)=[pts[j]for j in (a,b,c)]
                assert (x1-x0)*(y2-y0)-(x2-x0)*(y1-y0)>0
    projected=[max(abs(cos(i*pi/180-j*pi/3)) for j in range(3)) for i in range(361)]
    assert min(projected)>.86 and isclose(cos(pi/2),0,abs_tol=1e-8)
    assert all(wind(p,pi/2)==p for card in panels() for p in card[:2])
    return dict(plots=plots,counts=counts,nearTriangles=len(blade(6)[1]),farTriangles=len(blade(2)[1]),
                clumpBlades=24,clumpDetailed=24*len(blade(6)[1]),cardTriangles=2*len(list(panels())),
                minFacingRatio=round(min(projected),4),windSteps=65,azimuths=361,
                measuredGPUTime=False,measuredDrawCalls=False)

if __name__=='__main__':print(test()['counts'])
