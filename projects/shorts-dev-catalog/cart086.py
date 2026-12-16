"""The two wheels rotate with distance travelled. Body, hubs and spokes use the local project mesh."""
import hashlib
import numpy as np
from mane077 import fbx_channel
from snackmesh078 import body

FILE = '003-medieval-village-town-interior-exterior-mega-pack/EmaceArt/Slavic World/Meshes/EA03_Prop_Wehicule_Cart_03.fbx'
PIN = '26dbb642e5b3a70f6cff759b173628cf8ddaa0ed8753e5b9a473fbf5ab3a4390'


def cart(library):
    file = library / FILE
    blob = file.read_bytes()
    if hashlib.sha256(blob).hexdigest() != PIN:
        raise ValueError('Cart source changed')
    raw = fbx_channel(blob, 'Vertices', 'd').reshape(-1, 3)
    faces = np.array(body(file)['indices']).reshape(-1, 3)
    parts = [{i} for i in range(len(raw))]
    for a, b, c in faces:
        merged = parts[a] | parts[b] | parts[c]
        for i in merged:
            parts[i] = merged
    groups = [sorted(p) for i, p in enumerate(parts) if min(p) == i]
    if len(groups) != 38 or len(faces) != 1100:
        raise ValueError('Missing cart part')
    # Parts 6..16 and 17..27 include their hubs. 28 is the stationary axle.
    assignment = np.zeros(len(raw), dtype=int)
    for first, stop, code in [(6,17,1),(17,28,2)]:
        assignment[sum(groups[first:stop], [])] = code
    axle = raw[groups[28]]
    centre = (axle.min(0) + axle.max(0)) / 2
    pos = raw - centre
    if not (pos[assignment == 1, 0].min() > .4 and pos[assignment == 2, 0].max() < -.4):
        raise ValueError('Wheel crosses centre')
    radii = [np.linalg.norm(pos[groups[i],1:], axis=1).max() for i in (15,26)]
    radius = max(radii)
    if abs(radii[0]-radii[1]) > .003 or not .34 < radius < .36:
        raise ValueError('Unequal wheels')
    if np.ptp(assignment[faces], axis=1).any() or pos[assignment == 0, 1].min() <= -radius:
        raise ValueError('Wheel connected to body or base below ground')
    # The export duplicates the same plank vertex, forming two zero-area triangles.
    pos = pos.round(7)
    a, b, c = pos[faces].transpose(1,0,2)
    valid = np.linalg.norm(np.cross(b-a,c-a),axis=1) > 0
    if np.flatnonzero(~valid).tolist() != [935,1011]:
        raise ValueError('Unexpected plank topology')
    faces = faces[valid]
    return dict(xyz=pos.flatten().tolist(), indices=faces.flatten().tolist(),
                slots=assignment[faces[:,0]].tolist(), radius=float(radius))
