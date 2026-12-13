"""Reference arithmetic for the opaque face and curved slice experiments in 033."""
from itertools import product
from math import hypot, sqrt

directions = ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))

def exposed(cells):
    # Faces are identified by their owner and outward direction, independent of the camera.
    return {(p,d) for p in cells for d in directions
            if tuple(a+b for a,b in zip(p,d)) not in cells}

def block(p):
    return tuple(i//16 for i in p)

def touched(p):
    return {block(p)} | {block(tuple(a+b for a,b in zip(p,d))) for d in directions}

def curved_slice():
    # A unit cell intersects a circle centred at the grid origin.
    # Samples at its four corners have signed radius minus R.
    r=1.1
    corners=[(1,0),(2,0),(2,1),(1,1)]
    density=[hypot(x,y)-r for x,y in corners]
    # Exact crossing locations on the bottom and left edges.
    intersections=[[r,0.],[1.,sqrt(r*r-1)]]
    normals=[[a/r,b/r] for a,b in intersections]
    # Solve two tangent constraints in two dimensions, with no matrix inversion needed.
    x=r
    y=(r-normals[1][0]*x)/normals[1][1]
    err=sum(((x-a)*nx+(y-b)*ny)**2 for (a,b),(nx,ny) in zip(intersections,normals))
    assert 1<x<2 and 0<y<1 and err<1e-20 and sum(v<0 for v in density)==1
    return dict(density=density,points=intersections,normals=normals,vertex=[x,y],error=err)

def test():
    cells=set(product(range(2),repeat=3))
    before=exposed(cells)
    after=exposed(cells-{(1,1,1)})
    assert len(before)==len(after)==24
    assert len(after-before)==len(before-after)==3
    assert {p for p,d in after-before}=={(0,1,1),(1,0,1),(1,1,0)}
    assert len(exposed({(0,0,0)}))==6 and not exposed(set())
    assert len(exposed({(0,0,0),(1,1,1)}))==12
    seam={(15,2,2),(16,2,2)}
    assert len(exposed(seam))==10
    assert len(exposed(seam-{(16,2,2)})-exposed(seam))==1
    assert touched((16,2,2))=={(1,0,0),(0,0,0)}
    assert len(touched((1,1,1)))==1 and len(touched((0,0,0)))==4
    return dict(before=[48,len(before)],after=[42,len(after)],lost=3,revealed=3,
                blocks=[1,2,4],slice=curved_slice())

if __name__=='__main__':
    print(test())
