"""Keep the original bind-space part indices and dimensions of the 024 herd model."""
from pathlib import Path
from hashlib import sha256
import numpy as np
from snackmesh078 import body
from mane077 import fbx_channel

FILE = ('unity/VideoEditing/Assets/ThirdParty/YamyamAssetLibrary/'
        '024-nature-megapack-low-poly-extended-unity-godot-project-fbx/'
        'Low Poly ULTIMATE Pack URP/Low Poly -RG Nature Mega Pack/Meshesh/Other/Sheep.fbx')
MODEL = '147fd5b869387430824efdc576c3c93ce209fbe9bf52ad158d71edd579bf8072'
IMPORT = '74d946e48b726b8596caf5c01d81dd304a024c7b34f1a8c1d4f3fc85693d5d65'


def setup(repo):
    file=Path(repo)/FILE
    raw=file.read_bytes()
    assert sha256(raw).hexdigest()==MODEL and sha256(Path(str(file)+'.meta').read_bytes()).hexdigest()==IMPORT
    assert raw.count(b'PolygonVertexIndex')==1
    mesh=body(file)
    xyz=np.asarray(mesh['xyz']).reshape(-1,3)
    tri=np.asarray(mesh['indices']).reshape(-1,3)
    assert xyz.shape==(409,3) and tri.shape==(752,3)
    extent=np.ptp(fbx_channel(raw,'Vertices','d').reshape(-1,3),axis=0)
    # Map distinct islands, including the hooves in a second material, to rigid joints.
    component=np.arange(len(xyz))
    for face in tri:
        component[np.isin(component,component[face])]=component[face[0]]
    joints=[0]*len(xyz)
    pivots=[[.5,.5,.5] for _ in range(5)]
    assert len(set(component))==9
    for key in np.unique(component):
        ids=np.flatnonzero(component==key)
        part=xyz[ids]
        # The forefeet rest 0.0032 normalised units higher than the hind feet.
        if part[:,1].min()>.004:
            continue
        a,_,c=(part.max(0)+part.min(0))/2
        joint=1+int(a>.5)+2*int(c>.5)
        pivots[joint]=[float(a),.395,float(c)]
        assert len(ids)==(25 if joint>=3 else 30)
        for i in ids:
            joints[int(i)]=joint
    assert [joints.count(i) for i in range(5)]==[299,30,30,25,25]
    assert all(len(set(joints[j] for j in face))==1 for face in tri)
    return dict(mesh,joints=joints,pivots=np.asarray(pivots).round(6).ravel().tolist(),
                size=(extent/extent[2]).round(7).tolist())
