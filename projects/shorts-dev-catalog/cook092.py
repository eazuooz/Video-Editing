"""Read the cookware, meat, logs and hearth stones from the project's four FBXs."""
import re
import numpy as np
from mane077 import fbx_channel
from series import R, sha

HOME=R/'unity/VideoEditing/Assets/ThirdParty/YamyamAssetLibrary'
MODELS=[('007','CookingPot_1_A.fbx'),('053','Meat_3_A.fbx'),
        ('024','Wooden Log_1.fbx'),('024','Stone_1.fbx')]


def files():
    for code,name in MODELS:
        root,=(p for p in HOME.glob(code+'-*')if p.is_dir())
        path,=root.rglob(name)
        assert path.resolve().is_relative_to(HOME.resolve())
        yield path


def signature():
    return {f.relative_to(R).as_posix():sha(f) for p in files()
            for f in (p,p.with_suffix('.fbx.meta'))}


def pieces(data):
    for segment in re.split(b'(?=\\x08Verticesd)',data)[1:]:
        raw=fbx_channel(segment,'Vertices','d').reshape((-1,3))
        face=fbx_channel(segment,'PolygonVertexIndex','i')
        slots=fbx_channel(segment,'Materials','i')
        end=np.flatnonzero(face<0)
        polys=np.split(np.where(face<0,~face,face),end+1)[:-1]
        assert end[-1]==len(face)-1 and len(slots) in (1,len(polys))
        assert np.isfinite(raw).all()
        xyz=(raw-raw.min(axis=0))/np.ptp(raw,axis=0)
        tri=[];mat=[]
        for i,p in enumerate(polys):
            assert len(p)>=3 and 0<=p.min()<=p.max()<len(raw)
            for j in range(1,len(p)-1):
                tri.extend([int(p[0]),int(p[j]),int(p[j+1])])
                mat.append(int(slots[i%len(slots)]))
        yield dict(xyz=xyz.round(7).flatten().tolist(),tri=tri,mat=mat)


def kit():
    meshes=[x for path in files()for x in pieces(path.read_bytes())]
    # Lid and body are separate geometry chunks. The pivot of the lid is local.
    assert [len(m['xyz'])//3 for m in meshes]==[321,358,202,94,26]
    return dict(zip(('lid','pot','meat','log','stone'),meshes,strict=True))
