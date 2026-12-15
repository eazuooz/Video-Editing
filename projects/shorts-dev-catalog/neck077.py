"""Geometry for the Unity mane lesson. Coordinates stay in Horse.fbx bind space."""
from functools import lru_cache
import numpy as np
import mane077 as m

STRAND=40
GUIDE=44
CORNERS=m.crest().faces[m.plant().triangle[STRAND]]
WEIGHTS=m.plant().weights[STRAND]
YELLOW=0xffc060
BROWN=0x67332c
TINT=m.swatch(m.plant().uv)

@lru_cache(None)
def body():
    data=(m.R/m.MODEL).read_bytes()
    if m.sha256(data).hexdigest()!=m.HASH:raise ValueError('Unexpected mesh')
    points=m.fbx_channel(data,'Vertices','d')
    ids=m.fbx_channel(data,'PolygonVertexIndex','i')
    slots=m.fbx_channel(data,'Materials','i')
    end=np.flatnonzero(ids<0)+1
    polygons=np.split(np.where(ids<0,~ids,ids),end[:-1])
    index=[];material=[]
    for p,s in zip(polygons,slots,strict=True):
        for j in range(1,len(p)-1):
            index.extend([int(p[0]),int(p[j]),int(p[j+1])])
            material.append(int(s))
    assert points.size==3379*3 and len(material)==6565
    assert min(index)==0 and max(index)<3379 and set(material)=={0,1,2}
    return dict(xyz=points.round(8).tolist(),indices=index,slots=material)

@lru_cache(None)
def samples():
    return list(m.simulate())

def snapshot(k):
    if not 0<=k<=75:raise ValueError(k)
    return samples()[k]

def restore(k):
    """The actual free guess and the length-constrained update for one guide."""
    if not 2<=k<=75:raise ValueError(k)
    prev=snapshot(k-1)['lines'][GUIDE]
    before=snapshot(k-2)['lines'][GUIDE]
    target=snapshot(k)['target'][GUIDE]
    guess=prev+.885*(prev-before)+.051*(target-prev)
    guess[0]=target[0]
    return guess,snapshot(k)['lines'][GUIDE]

def strip_texture(div=8):
    """Barycentric tessellation of the neck strip with the same two-colour swatch."""
    if div<1:raise ValueError(div)
    samples=[]
    def w(a,b):return ((div-a-b)/div,a/div,b/div)
    for a in range(div):
        for b in range(div-a):
            samples.append([w(a,b),w(a+1,b),w(a,b+1)])
            if a+b<div-1:
                samples.append([w(a+1,b+1),w(a,b+1),w(a+1,b)])
    samples=np.array(samples)
    tri=np.einsum('ijk,nkl->nijl',samples,m.crest().faces)
    uv=np.einsum('ijk,nkl->nijl',samples,m.crest().uv)
    return tri.reshape(-1,3,3),m.swatch(uv.mean(2).reshape(-1,2))

@lru_cache(None)
def swatch_faces():
    tri,colour=strip_texture()
    return [(v,int(c)) for v,c in zip(tri,colour,strict=True)]

def straight(length=.26):
    p=m.plant()
    shape=p.roots[:,None,:]+np.linspace(.0,length,7)[None,:,None]*np.stack((
        np.zeros(100),np.ones(100)*.4,p.side),axis=-1)[:,None,:]
    return shape

def surface(t=0.):
    return m.turn(CORNERS,t)

def root(t=0.):
    return WEIGHTS@surface(t)

def stretch(curve):
    return np.linalg.norm(np.diff(curve,axis=0),axis=1)
