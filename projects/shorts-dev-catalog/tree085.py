"""Build centre-anchored instances of the project trees without editing their source assets."""
import numpy as np
from snackmesh078 import body
from mane077 import fbx_channel


def tree(file):
    raw = fbx_channel(file.read_bytes(),'Vertices','d').reshape(-1,3)
    mesh = body(file)
    triangles = np.array(mesh['indices']).reshape(-1,3)
    if set(mesh['indices']) != set(range(len(raw))):
        raise ValueError('Unreferenced vertices')

    # Connected components separate the material of the trunk from the canopy.
    groups = [{i} for i in range(len(raw))]
    for a,b,c in triangles:
        if groups[a] is groups[b] is groups[c]:
            continue
        group = groups[a] | groups[b] | groups[c]
        for i in group:
            groups[i] = group
    base = raw[:,1].min()
    height = np.ptp(raw[:,1])
    bottom = np.flatnonzero(raw[:,1] <= base+.03*height)
    wood = groups[bottom[0]]
    if not set(bottom) <= wood or len(wood)==len(raw):
        raise ValueError('Ambiguous base or canopy')
    pivot = raw[bottom].mean(axis=0)
    pivot[1] = base
    points = (raw-pivot)/height
    slots = [0 if a in wood else 1 for a,_,_ in triangles]
    if min(points[i,1] for i in range(len(raw)) if i not in wood)<.2:
        raise ValueError('Canopy touches soil')
    return dict(xyz=points.flatten().round(7).tolist(),indices=mesh['indices'],slots=slots)
