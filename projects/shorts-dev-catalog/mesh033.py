"""Build the five independent mesh examples in local coordinates for the Unity pilot."""
from itertools import product
from math import sqrt, hypot, atan2
from voxel033 import exposed, curved_slice, touched

def face(p, d):
    # Three vertices follow the outward normal. Emit flat-shaded quads with no internal faces.
    axis = next(i for i in range(3) if d[i])
    u, v = (axis+1)%3, (axis+2)%3
    if d[axis] < 0:
        u,v=v,u
    corners=[]
    for i,j in [(0,0),(1,0),(1,1),(0,1)]:
        c=list(p)
        c[axis]+=max(d[axis],0)
        c[u]+=i
        c[v]+=j
        corners.append(c)
    # a x b should face outwards (the side that is visible).
    a,b=([q-r for q,r in zip(c,corners[0])] for c in (corners[1],corners[3]))
    normal=tuple(a[i-2]*b[i-1]-a[i-1]*b[i-2] for i in range(3))
    assert normal==d
    return corners

def surface(cells,reference=None):
    sides=exposed(cells)
    baseline=sides if reference is None else exposed(reference)
    return [dict(cell=list(p),normal=list(d),quad=face(p,d),changed=(p,d) not in baseline)
            for p,d in sorted(sides)]

def contour():
    # Derive the adjacent dual vertices from the same circle as the enlarged example.
    r=1.1
    q=sqrt(r*r-1)
    hits=[(r,0),(1,q),(q,1),(0,r)]
    vertices=[]
    for p,z in zip(hits,hits[1:]):
        scale=r*r/(r*r+p[0]*z[0]+p[1]*z[1])
        x,y=(scale*(a+b) for a,b in zip(p,z))
        for nx,ny in (p,z):
            assert abs(x*nx+y*ny-r*r)<1e-10
        vertices.append([x,y])
    assert all(abs(i-j)<1e-10 for i,j in zip(curved_slice()['vertex'],vertices[0]))
    ring=[[sx*x,sy*y] for x,y in vertices for sx,sy in product((-1,1),repeat=2)]
    ring.sort(key=lambda p:atan2(p[1],p[0]))
    assert len(ring)==12 and all(0<hypot(*p)-r<.1 for p in ring)
    return dict(radius=r,hits=[list(p) for p in hits],arc=vertices,ring=ring)

def make():
    stack=set(product(range(3),repeat=3))
    hole=stack-{(1,1,0)}
    apart={(0,0,0),(2,0,0)}
    pair={(0,0,0),(1,0,0)}
    seam={(15,2,2),(16,2,2)}
    opened=seam-{(16,2,2)}
    solid=set(product(range(2),repeat=3))
    notch=solid-{(1,1,1)}
    scenes=dict(
        stack=surface(stack,hole),hollow=surface(hole,stack),
        separated=surface(apart),pair=surface(pair),
        leftRight=surface(seam,opened),rightGone=surface(opened,seam),
        eight=surface(solid,notch),seven=surface(notch,solid))
    assert [len(s) for s in scenes.values()]==[54,58,12,10,10,6,24,24]
    assert [sum(row['changed'] for row in scenes[k]) for k in ('stack','hollow','rightGone','eight','seven')]==[1,5,1,3,3]
    return dict(**scenes,curve=contour(),blocks=[list(p) for p in sorted(touched((16,2,2)))])

if __name__=='__main__':
    from series import P,Q,sha,read,store
    from pathlib import Path
    result=make()
    evidence=dict(geometry=result,driver=sha(Path(__file__)),basis=sha(P/'voxel033.py'),unityCaptured=False)
    path=Q/'033'/('model-'+evidence['driver'][:16]+'.json')
    if not path.exists():store(path,evidence)
    assert read(path)==evidence
    print(path.name,sha(path))
