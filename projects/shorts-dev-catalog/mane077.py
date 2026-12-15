"""A local strand example on the neck of the project's horse. Model units, 60 Hz."""
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from hashlib import sha256
from math import pi,sin,cos
import re
import struct
import zlib
import numpy as np

MODEL='unity/VideoEditing/Assets/ThirdParty/YamyamAssetLibrary/083-free-stylized-medieval-village-unity-urp/Stylized Medieval Kingdom URP/Models/Animals/Horse.fbx'
HASH='ce4bb4202ba8adce5ebdaef6615455b51eaa4667b39be72ce95d2e36c5d35b33'
META='de7828072021f3e7ac5967a3de00ace2dce4b027fa5964d2970aa8b0027c7854'
# Seven contiguous quads on each side of the ridge. Stop before the UV seam.
NECK=((411,371,336,186,373,1263,451),(1753,1713,1678,1528,1715,2605,1793))
SEGMENTS=6
COUNT=100
GUIDES=10
HZ=60
R=Path(__file__).resolve().parents[2]

def fbx_channel(blob,tag,kind):
    """Read a numeric array in the pinned binary FBX, including compressed arrays."""
    m=re.search(bytes([len(tag)])+(tag+kind).encode('ascii'),blob)
    if not m:raise ValueError(tag)
    length,flag,size=struct.unpack_from('<III',blob,m.end())
    data=blob[m.end()+12:m.end()+12+size]
    if flag==1:data=zlib.decompress(data)
    if flag not in (0,1):raise ValueError(flag)
    a=np.frombuffer(data,dtype='<f8' if kind=='d' else '<i4')
    if len(a)!=length:raise ValueError(tag)
    return a

def area(tri):
    u=tri[:,1]-tri[:,0];v=tri[:,2]-tri[:,0]
    return np.linalg.norm(np.cross(u,v),axis=1)/2

@dataclass
class Strip:
    ids:np.ndarray
    faces:np.ndarray
    uv:np.ndarray

@lru_cache(maxsize=1)
def crest():
    f=R/MODEL
    data=f.read_bytes()
    if sha256(data).hexdigest()!=HASH or sha256(Path(str(f)+'.meta').read_bytes()).hexdigest()!=META:
        raise ValueError('Horse asset has changed')
    points=fbx_channel(data,'Vertices','d').reshape(-1,3)
    indices=fbx_channel(data,'PolygonVertexIndex','i')
    uv=fbx_channel(data,'UV','d').reshape(-1,2)
    uvid=fbx_channel(data,'UVIndex','i')
    mats=fbx_channel(data,'Materials','i')
    ends=np.flatnonzero(indices<0)+1
    assert ends[-1]==len(indices)==len(uvid) and len(mats)==len(ends)
    pick=[]
    for side in NECK:
        for face in side:
            first=ends[face-1]
            assert ends[face]-first==4 and mats[face]==0
            pick.extend(first+np.array([[0,1,2],[0,2,3]]))
    corners=indices[pick]
    ids=np.where(corners<0,~corners,corners)
    faces=points[ids]
    assert np.min(area(faces))>0
    return Strip(ids,faces,uv[uvid[pick]])

def blend(tri,w):
    return np.einsum('ijk,ij->ik',tri,w)

def dye():
    """Own 32 x 8 two-colour swatch in UV space, not a sampled game texture."""
    y,x=np.indices((8,32))
    stripes=np.where((x+y//4)%4<2,0xffc060,0x67332c)
    return stripes

def swatch(uv):
    tex=dye()
    x,y=np.floor((uv%1)*(tex.shape[1],tex.shape[0])).astype(int).T
    return tex[y,x]

@dataclass
class Pattern:
    triangle:np.ndarray
    weights:np.ndarray
    roots:np.ndarray
    uv:np.ndarray
    guides:np.ndarray
    assigned:np.ndarray
    side:np.ndarray

@lru_cache(maxsize=1)
def plant():
    strip=crest()
    tri=strip.faces
    weights=[];indices=[]
    # 50 roots per side. Stratify cumulative *area*, not triangle number.
    seq=np.arange(COUNT//2)
    for start in (0,14):
        cdf=np.cumsum(area(tri[start:start+14]))
        spot=(seq+.5)*cdf[-1]/len(seq)
        i=np.searchsorted(cdf,spot)
        lower=np.r_[0.,cdf[:-1]][i]
        u=np.sqrt((spot-lower)/(cdf[i]-lower))
        v=((seq+.5)*.6180339887498949)%1
        weights.extend(np.stack((1-u,u*(1-v),u*v),axis=1))
        indices.extend(i+start)
    loc=np.asarray(indices);w=np.asarray(weights)
    roots=blend(tri[loc],w)
    order=np.stack((roots[:50,0].argsort(),50+roots[50:,0].argsort())).ravel()
    loc=loc[order];w=w[order];roots=roots[order]
    uv=blend(strip.uv[loc],w)
    side=np.sign(roots[:,2])
    assert set(side[:50])=={-1} and set(side[50:])=={1}
    guides=np.arange(4,COUNT,COUNT//GUIDES)
    # Each strand follows a nearby guide on the same side of the neck.
    gap=np.linalg.norm(roots[:,None]-roots[guides][None,:],axis=-1)
    gap[side[:,None]!=side[guides][None,:]]=np.inf
    return Pattern(loc,w,roots,uv,guides,np.argmin(gap,axis=1),side)

def turn(points,yaw):
    """Rotation fades out towards the base of the neck. Positive yaw turns towards +Z."""
    x,y,z=np.moveaxis(points,-1,0)
    u=np.clip((x-.39)/.62,0,1)*np.clip((y-1.20)/.21,0,1)
    angle=yaw*u*u*(3.-2.*u)
    a,b=np.cos(angle),np.sin(angle)
    return np.stack((.39+a*(x-.39)-b*z,y,b*(x-.39)+a*z),axis=-1)

def bound(yaw):
    p=plant()
    return blend(turn(crest().faces,yaw)[p.triangle],p.weights)

def unit(v):
    return v/np.maximum(1.e-10,np.linalg.norm(v,axis=-1,keepdims=True))

def style(gather=.52):
    """Draw strands out and then down, keeping each root on the surface."""
    if not 0<=gather<=1:raise ValueError(gather)
    p=plant()
    along=np.linspace(0,1,SEGMENTS+1)[None,:]
    x=p.roots[:,0,None]
    distal=along**2
    length=(.89+.10*np.cos(14*x)+.05*np.sin(123*x))*np.clip(.52+(x-.4)*2.,.52,1.)
    delta=np.stack((-.155*along*length,.078*np.sin(3.9*along)-.192*distal*length,
        p.side[:,None]*(.141*np.sin(1.95*along)+.078*along+.067*distal*np.clip((.67-x)*5,0,1))),axis=-1)
    offset=p.roots[p.guides[p.assigned]]-p.roots
    return p.roots[:,None,:]+delta+gather*distal[:,:,None]*offset[:,None,:]

def yaw_at(tick):
    t=np.clip((tick-8)/23,0,1)
    return .48*(.5-.5*cos(pi*t))

def simulate(steps=75):
    """Ten constrained chains. Transfer their displacements to 90 rest curves."""
    p=plant();rest=style()
    prev=None;velocity=0.
    for tick in range(steps+1):
        yaw=yaw_at(tick)
        root=bound(yaw)
        target=turn(rest,yaw)
        target+=(root-target[:,0])[:,None,:]
        guide=target[p.guides]
        if prev is None:prev=guide.copy()
        lengths=np.linalg.norm(np.diff(guide,axis=1),axis=2,keepdims=True)
        free=prev+.885*velocity+.051*(guide-prev)
        free[:,0]=guide[:,0]
        # Root-to-tip pass preserves segment lengths even during a quick turn.
        for j in range(1,SEGMENTS+1):
            free[:,j]=free[:,j-1]+lengths[:,j-1]*unit(free[:,j]-free[:,j-1])
        velocity=free-prev
        prev=free
        lines=target+(free-guide)[p.assigned]
        yield dict(tick=tick,yaw=yaw,lines=lines,roots=root,guides=free,target=target)
