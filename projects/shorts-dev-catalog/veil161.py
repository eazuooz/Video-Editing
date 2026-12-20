"""Bookshop camera study in frame pixels and forward metres. No game implementation is assumed."""
from math import hypot, isfinite, pi, sin

# Orthographic camera, +X towards the right and +Y up in world space.
SCALE = 120
NEAR, READER, FAR = 4., 6., 8.
RAMP = 240.
CASES = ('solid','mask','bothShelves','cut','fixed','silhouette','front')


def reader(tick):
    if type(tick) is not int or not 0 <= tick <= 120:
        raise ValueError('Use a frame from 0 to 120')
    return (tick/30.-2, .06*sin(pi*tick/15)**2, READER)


def project(xyz):
    x,y,z=xyz
    if z<=0 or not all(isfinite(a) for a in xyz):
        raise ValueError('Cannot project point')
    return (540+SCALE*x,540-SCALE*y,z)


def mask(radius):
    if radius<0 or not isfinite(radius):
        raise ValueError('Screen distance required')
    return min(1., radius/RAMP)


def cut(value,threshold,wallDepth,readerDepth):
    if not (0<=value<=1 and 0<=threshold<=1 and 0<wallDepth and 0<readerDepth):
        raise ValueError('Invalid clip inputs')
    return wallDepth<readerDepth and value<threshold


def frame(case,tick,threshold=.5):
    if case not in CASES or not 0<=threshold<=1:
        raise ValueError('Invalid experiment')
    x,y,z=project(reader(tick))
    if case=='front':
        # Walking through the open aisle brings the reader closer than the shelf.
        z=3.
    cx,cy=(300.,540.) if case=='fixed' else (x,y)
    return dict(case=case,tick=tick,reader=[x,y,z],centre=[cx,cy],cutoff=threshold,
                radius=RAMP*threshold)


def probe(scene,x,y,readerPixel):
    """A ray crosses two full shelves and optionally the reader. Reader shape supplied by renderer."""
    if type(readerPixel) is not bool or not (0<=x<1080 and 0<=y<1080):
        raise ValueError('Need a valid point on the square panel')
    case=scene['case']
    z=scene['reader'][2]
    cx,cy=scene['centre']
    a=mask(hypot(x-cx,y-cy))
    def removed(depth):
        if case=='bothShelves':
            return a<scene['cutoff']
        return case in ('cut','fixed','front') and cut(a,scene['cutoff'],depth,z)
    stack=[(10.,'floor')]
    if readerPixel:
        stack.append((z,'reader'))
    for depth,name in ((NEAR,'near'),(FAR,'far')):
        if not removed(depth):
            stack.append((depth,name))
    visible=min(stack)[1]
    if case=='silhouette' and readerPixel and z>min(stack)[0]:
        visible='silhouette'
    return dict(mask=a,nearRemoved=removed(NEAR),farRemoved=removed(FAR),
                result='mask' if case=='mask' else visible)


def report():
    tests={}
    for case in CASES:
        scene=frame(case,60)
        tests[case]=dict(onReader=probe(scene,540,540,True),
                         nextToReader=probe(scene,650,540,False),
                         atEdge=probe(scene,660,540,False))
    return dict(tests=tests,axis='Camera depth in metres, screen Y down, square 1080',
                readerMetres=[NEAR,READER,FAR],rampPixels=RAMP,
                centrePixels=[frame('cut',t)['centre'] for t in (0,60,120)],
                thresholdToRadius=[[k,frame('cut',60,k)['radius']] for k in (.25,.5,.75)],
                limitation='Two flat shelves span the tested rays. The mask only changes visible pixels; collision geometry is unchanged.')
