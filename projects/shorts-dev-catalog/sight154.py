"""Original village test. Metres, +Y up, +Z north, +X east, 60 Hz.

Only the perspective camera decides which triangles to keep. The map shows
all footprints and the camera wedge. Counts describe this CPU filter only.
"""
from math import cos, isfinite, radians, sin

HZ, END = 60, 120
CASES = ('turn', 'lower')
WIDTH, HEIGHT = 960, 540
EYE = (0, 2, 0)
NEAR, FAR = 1, 30
WALL_Z, HALF_WALL = 5, 1.5
HOUSES = {'west': -18, 'left': -6.5, 'middle': 0, 'right': 6.5}


def _number(v):
    return type(v) in (int, float) and isfinite(v)


def scene(wall_height):
    """Mesh vertices and outward-wound index triples. One opaque wall face."""
    if not _number(wall_height) or not 3 <= wall_height <= 4:
        raise ValueError('The wall travels from 4 to 3 metres')
    wall = [[x, y, WALL_Z] for x, y in ((-HALF_WALL, 0), (HALF_WALL, 0),
                                       (HALF_WALL, wall_height), (-HALF_WALL, wall_height))]
    result = {'wall': dict(vertices=wall, triangles=[[0, 3, 2], [0, 2, 1]])}
    profile = [(-2, 0), (2, 0), (2, 3), (0, 5), (-2, 3)]
    for name, centre in HOUSES.items():
        vertices = [[centre+x, y, z] for z in (10, 14) for x, y in profile]
        triangles = [[0, 4, 2], [0, 2, 1], [4, 3, 2], [5, 6, 7], [5, 7, 9], [9, 7, 8]]
        for i in range(5):
            j = (i+1) % 5
            triangles.extend([[i, j, j+5], [i, j+5, i+5]])
        result[name] = dict(vertices=vertices, triangles=triangles)
    return result


def camera(yaw):
    """Level pinhole camera. Horizontal field of view is 90 degrees."""
    if not _number(yaw) or not -180 <= yaw <= 180:
        raise ValueError('Expected finite yaw in degrees')
    a = radians(yaw)
    s, c = sin(a), cos(a)
    return dict(eye=list(EYE), yaw=yaw, forward=[s, 0, c], right=[c, 0, -s],
                near=NEAR, far=FAR, tanHalfX=1, tanHalfY=HEIGHT/WIDTH, size=[WIDTH, HEIGHT])


def _local(cam, point):
    x, y, z = [a-b for a, b in zip(point, cam['eye'])]
    s, _, c = cam['forward']
    return c*x-s*z, y, s*x+c*z


def project(cam, point):
    """Unclipped continuous image coordinates, top-left origin. No point behind eye."""
    x, y, d = _local(cam, point)
    if d <= 1e-10:
        return None
    w, h = cam['size']
    return [w/2+w*x/(2*d*cam['tanHalfX']), h/2-h*y/(2*d*cam['tanHalfY'])]


def frustum(cam, vertices):
    """Conservative six-plane rejection. A boundary touch stays a candidate."""
    if not vertices:
        raise ValueError('Need at least one vertex')
    distances = []
    for p in vertices:
        x, y, d = _local(cam, p)
        a, b = d*cam['tanHalfX'], d*cam['tanHalfY']
        distances.append((a+x, a-x, b+y, b-y, d-cam['near'], cam['far']-d))
    if any(max(v) < -1e-10 for v in zip(*distances)):
        return 'outside'
    return 'inside' if min(map(min, distances)) >= -1e-10 else 'boundary'


def at_wall(cam, point):
    """Intersect the eye-to-vertex segment with the wall plane, before the vertex."""
    ox, oy, oz = cam['eye']
    x, y, z = point
    if not oz < WALL_Z < z:
        return None
    t = (WALL_Z-oz)/(z-oz)
    return [ox+t*(x-ox), oy+t*(y-oy)]


def covered(cam, vertices, height):
    # All experiment cameras share the same eye. On any in-frame ray to a
    # house, its wall crossing is inside the clip planes (z=5, yaw 0..90).
    # On the far side of z=5 the shadow of the closed rectangle is convex.
    # Thus checking every vertex proves containment of every triangle.
    if not vertices or not _number(height) or height <= 0:
        raise ValueError('Need vertices and a positive wall height')
    for p in vertices:
        hit = at_wall(cam, p)
        if hit is None or abs(hit[0]) > HALF_WALL or not 0 <= hit[1] <= height:
            return False
    return True


def front(cam, a, b, c):
    """Outward normal faces the eye. Reversing the winding reverses the sign."""
    u, v, w = (p-q for p, q in zip(b, a))
    x, y, z = (p-q for p, q in zip(c, a))
    normal = (v*z-w*y, w*x-u*z, u*y-v*x)
    return sum(n*(o-p) for n, o, p in zip(normal, cam['eye'], a)) > 0


def _map(cam, meshes):
    wedge = []
    for distance, side in ((NEAR,-1), (FAR,-1), (FAR,1), (NEAR,1)):
        wedge.append([cam['eye'][k]+distance*(cam['forward'][k]+side*cam['right'][k])
                      for k in (0, 2)])
    footprints = {}
    for name, m in meshes.items():
        x, _, z = zip(*m['vertices'])
        footprints[name] = [min(x), min(z), max(x), max(z)]
    return dict(eyeXZ=[cam['eye'][0], cam['eye'][2]], wedgeXZ=wedge, boundsXZ=footprints)


def frame(case, tick):
    """Turn from east to north. Then lower the wall with the camera unchanged."""
    if case not in CASES or type(tick) is not int or not 0 <= tick <= END:
        raise ValueError('Expected turn or lower, integer tick 0..120')
    u = tick/END
    cam = camera(90*(1-u) if case == 'turn' else 0)
    height = 4 if case == 'turn' else 4-u
    meshes = scene(height)
    objects = {}
    counts = dict(input=0, afterFrustum=0, afterWall=0, afterBackface=0)
    for name, m in meshes.items():
        v, faces = m['vertices'], m['triangles']
        field = frustum(cam, v)
        inside = field != 'outside'
        hidden = inside and name != 'wall' and covered(cam, v, height)
        keep = inside and not hidden
        ids = [i for i, (a,b,c) in enumerate(faces) if front(cam,v[a],v[b],v[c])] if keep else []
        objects[name] = dict(frustum=field, hiddenByWall=hidden, kept=ids)
        counts['input'] += len(faces)
        counts['afterFrustum'] += len(faces) if inside else 0
        counts['afterWall'] += len(faces) if keep else 0
        counts['afterBackface'] += len(ids)
    return dict(case=case, tick=tick, camera=cam, wallHeight=height, top=_map(cam, meshes),
                objects=objects, triangles=counts)


def report():
    cam = camera(0)
    peak = scene(4)['middle']['vertices'][3]
    heights = [4, 3.5, 3]
    # At height 3 the top of the wall cuts the front gable at y=4, halfway
    # from the eaves to the peak. The two lower front triangles stay hidden.
    return dict(hz=HZ, ticks=[0, END], camera=cam, peak=peak, peakAtWall=at_wall(cam, peak),
                peakXY=project(cam, peak), wallHeights=heights,
                wallTopXY=[project(cam, [0,h,WALL_Z]) for h in heights],
                exposedGable=dict(triangle=2, atHeight=3, outlineXY=[
                    project(cam, p) for p in ([-1,4,10],peak,[1,4,10])]),
                snapshots={k:frame(case,t)['triangles'] for k,case,t in (
                    ('east','turn',0), ('north','turn',END), ('touch','lower',60), ('roof','lower',END))},
                unit='CPU candidate triangles, whole meshes then front faces. No raster or timing.',
                gameImplementation=False, engineMeasured=False)
