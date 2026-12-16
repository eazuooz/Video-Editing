"""Open the selected Library 065 drawstring bag along one complete cloth loop."""
from collections import Counter
from math import hypot
from snackmesh078 import body


def pouch(path):
    mesh = body(path)
    vertices = list(zip(*[iter(mesh['xyz'])]*3, strict=True))
    triangles = list(zip(*[iter(mesh['indices'])]*3, strict=True))
    if len(vertices)!=192 or len(triangles)!=380 or path.name!='Bag_3.fbx':
        raise ValueError('Use the documented drawstring mesh')
    surface = [tri for tri in triangles if max(vertices[i][1] for i in tri)<.8]
    directed = [(tri[j-1],tri[j]) for tri in surface for j in range(3)]
    pairs = Counter(tuple(sorted(edge)) for edge in directed)
    boundary = [(i,j) for i,j in directed if pairs[tuple(sorted((i,j)))]==1]
    ring = sorted(i for i,j in boundary)
    assert len(surface)==154 and set(ring)=={j for _,j in boundary}
    assert len(set(ring))==len(ring)==12 and min(vertices[i][1] for i in ring)>.74
    keep = sorted({i for tri in surface for i in tri})
    index = {i:k for k,i in enumerate(keep)}
    points = [(vertices[i][0],vertices[i][1],vertices[i][2]) for i in keep]
    faces = [[index[i] for i in tri] for tri in surface]
    slots = [1]*len(faces)
    # Follow the ragged edge up to a gold welt, then turn down into the lining.
    rays = {}
    for i in ring:
        x,_,z = vertices[i]
        length = hypot(x-.5,z-.5)
        rays[i] = ((x-.5)/length,(z-.5)/length)
    for r,y,slot in [(.31,.91,1),(.33,.96,2),(.33,1.,2),(.27,1.,2),(.22,.66,0)]:
        next_index = {}
        for i in ring:
            x,z = rays[i]
            next_index[i] = len(points)
            points.append((.5+x*r,y,.5+z*r))
        for i,j in boundary:
            faces.extend([[index[j],index[i],next_index[i]],[index[j],next_index[i],next_index[j]]])
            slots.extend([slot,slot])
        index = next_index
    centre = len(points)
    points.append((.5,.65,.5))
    for i,j in boundary:
        faces.append([index[j],index[i],centre])
        slots.append(0)
    return dict(xyz=[round(x,7) for p in points for x in p],indices=[i for tri in faces for i in tri],slots=slots)
