"""Independent CPU checks for a moving camera, nearest-point texture and short cloud ray."""
from math import dist, exp, isclose, radians, tan


def lateral_shift(depth,translation):
    # Image coordinate in a 1080 px viewport at a 90 degree horizontal field of view.
    assert depth>0
    return 540 - (540 / tan(radians(45))) * translation/depth


def nearest(pos,points):
    return min((dist(pos,p),i) for i,p in enumerate(points))


def integrate(densities,step):
    """Remaining background intensity for one unlit ray. No scattering term in this illustration."""
    assert step>0
    light=1.0
    result=[]
    for d in densities:
        assert d>=0
        light*=exp(-d*step)
        result.append(light)
    return result


def trial():
    # The six faces of the background translate with the camera. Near objects do not.
    x=[round(lateral_shift(depth,2),5) for depth in [6,60]]+[lateral_shift(6,0)]
    assert x==[360,522,540]
    # Square cells [0,1) and [1,2) share a boundary. Blue probe P lies in the former.
    centers=[[.18,.45],[1.06,.52],[.61,1.84],[1.87,1.67]]
    probes=[[.30,.50],[.96,.50]]
    best=[nearest(p,centers) for p in probes]
    assert [idx for d,idx in best]==[0,1] and all(p[0]<1 for p in probes)
    assert nearest([1,0],[[0,0],[2,0]])==(1,0)
    # Same number of samples, step length and background. Only density changes.
    thin=[0,.1,.2,.1,0,0]
    deep=[0,.1,.5,.8,.5,.1]
    rays=[]
    for row in [thin,deep,[0]*6]:
        result=integrate(row,1)
        doubled=integrate([d for d in row for _ in range(2)],.5)
        assert all(isclose(a,b)for a,b in zip(result,doubled[1::2],strict=True))
        rays.append(dict(density=row,transmission=[round(x,6)for x in result],remainingPercent=round(100*result[-1])))
    assert [r['remainingPercent']for r in rays]==[67,14,100]
    return dict(projectedPixels=x,points=centers,probes=probes,
                closest=[dict(index=i,distance=round(d,5)) for d,i in best],
                rays=rays,step=1,stepHalvedSamePath=True)


if __name__=='__main__':
    print(trial())
