"""Extract the project's actual bind geometry, keeping each material slot."""
from pathlib import Path
import numpy as np
from mane077 import fbx_channel

def body(path):
    data=Path(path).read_bytes()
    raw=fbx_channel(data,'Vertices','d').reshape((-1,3))
    face=fbx_channel(data,'PolygonVertexIndex','i')
    mats=fbx_channel(data,'Materials','i')
    end=np.flatnonzero(face<0)
    polys=np.split(np.where(face<0,~face,face),end+1)[:-1]
    assert end[-1]==len(face)-1 and len(mats) in (1,len(polys))
    extent=np.ptp(raw,axis=0)
    assert min(extent)>0
    norm=(raw-raw.min(axis=0))/extent
    # The rat's nose faces -Z. Turn around Y; the cheese and the plinth stay upright.
    if Path(path).name.startswith('EA_Animal_Rat'):
        norm[:,(0,2)]=1-norm[:,(0,2)]
    indices=[];slots=[]
    for j,p in enumerate(polys):
        assert len(p)>=3
        for k in range(1,len(p)-1):
            indices.extend([int(p[0]),int(p[k]),int(p[k+1])])
            slots.append(int(mats[j%len(mats)]))
    assert 0<=min(indices)<=max(indices)<len(raw)
    return dict(xyz=norm.flatten().round(7).tolist(),indices=indices,slots=slots)
