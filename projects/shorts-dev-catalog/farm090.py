"""Extract triangle colours from the original farm models and matching UV0 in the 060 atlas."""
from functools import lru_cache
from series import P, R, read, sha
from mane077 import fbx_channel
import numpy as np
from PIL import Image


@lru_cache(maxsize=1)
def plants():
    spec = read(P/'trials/090-props.json')
    assert sha(P/'trials/090-props.json')=='6b7a2333ee17a8e3f8cdb183abb79b8992b54969f36785dd8ee5477bb1a6572b'
    for path,digest in spec['files'].items():
        assert sha(R/path)==digest
    with Image.open(R/spec['paths'][-1]) as image:
        rgb = np.asarray(image.convert('RGB'),dtype=int)
    out=[]
    for path,record in zip(spec['selected'],spec['models'].values(),strict=True):
        data=(R/path).read_bytes()
        vertices=fbx_channel(data,'Vertices','d').reshape(-1,3)
        ids=fbx_channel(data,'PolygonVertexIndex','i')
        uv=fbx_channel(data,'UV','d').reshape(-1,2)
        tex=uv[fbx_channel(data,'UVIndex','i')]
        verts=np.where(ids<0,-ids-1,ids)
        assert len(tex)==len(ids) and len(vertices)==record['vertices']
        faces=[]
        start=0
        for stop in np.flatnonzero(ids<0):
            for j in range(start+1,stop):
                faces.append((start,j,j+1))
            start=stop+1
        polys=np.array(faces)
        assert len(polys)==record['triangles']
        x,y=np.clip((tex[polys].mean(axis=1)*1024).astype(int),0,1023).T
        r,g,b=rgb[1023-y,x].T
        points=vertices.copy()
        points[:,1]-=points[:,1].min()
        out.append(dict(vertices=points.round(6).reshape(-1).tolist(),
            indices=verts[polys].reshape(-1).tolist(),colors=(r*65536+g*256+b).tolist()))
    return out
