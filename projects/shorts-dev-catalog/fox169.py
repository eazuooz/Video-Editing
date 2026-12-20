"""One original terracotta fox on a turntable, with a side-view tile for comparison.

These are our illustrative grids and colours. The model makes no claims about
any game's renderer, a console's simultaneous colours, or its palette storage.
Camera: parallel oblique, +X right, +Y up, +Z near. One unit is one coarse cell.
The deck and a registration marker are returned separately from the fox mask.
"""
from collections import Counter
from functools import lru_cache
from math import ceil, cos, floor, pi, sin

HZ, END = 60, 120
CASES = ('gray', 'palette', 'shade', 'fine', 'card', 'solid')
WIDTH, HEIGHT = 32, 24
CLEAR = -1
GRAY = (0x232323,0x656565,0xb8b8b8,0xf6f6f6)
SHADES = (0x241d32,0x792739,0xa23529,0xc64a26,0xe76023,0xf58c2c,0xffb54e,0xfff4d9)
COLOURS = tuple(SHADES[i] for i in (0,2,5,7))
COARSE = (0,1,1,1,2,2,2,3)
DECK = ((-12,3,-6),(12,3,-6),(12,3,6),(-12,3,6),(10,3,5))
# Six baked fur bands, symmetrical about the vertical plane through the spine.
FUR = (1,2,3,4,5,6,6,5,4,3,2,1)


def _fox():
    """Closed, intersecting lofts. Faces are (a,b,c,shade,part), outward winding."""
    points,faces=[],[]
    def add(p):
        points.append(p)
        return len(points)-1

    def loft(axis,part,rows,bands):
        # Each row is centre xyz, transverse radius, depth radius.
        # X lofts are cut in YZ, Y lofts in XZ.
        rings=[]
        for x,y,z,r,d in rows:
            ring=[]
            for j in range(12):
                u,v=r*cos(j*pi/6),d*sin(j*pi/6)
                ring.append(add((x,y-u,z+v) if axis=='x' else (x+u,y,z+v)))
            rings.append(ring)
        for arc,a,b in zip(bands,rings[:-1],rings[1:],strict=True):
            for j in range(12):
                k=(j+1)%12
                shade=arc[j] if isinstance(arc,tuple) else arc
                faces.extend(((a[j],b[j],b[k],shade,part),(a[j],b[k],a[k],shade,part)))
        for end in (0,-1):
            ids=rings[end]
            mid=add(rows[end][:3])
            band=bands[end]
            for j in range(12):
                p,q=ids[j],ids[(j+1)%12]
                faces.append((mid,q if end else p,p if end else q,
                              band[j] if isinstance(band,tuple) else band,part))

    # A high cream-tipped brush, a low long body and four staggered dark boots.
    loft('x','brush',[(-14.8,18.2,4.9,.28,.22),(-13,15.7,4.1,2.8,1.9),
                      (-11,13.6,3,3.6,2.9),(-8,11,1.9,3.1,2.4),(-4,10,0,1.5,1.1)],
         [7,7,FUR,FUR])
    for near in (-1,1):
        for root in (-3.8,4.2):
            x,z=root-near*1.55,near*1.55
            loft('y','leg',[(x+.42,3,z,1.34,.85),(x+.42,4.15,z,1.34,.9),
                            (x,5.7,z,.85,.73),(x,9.5,z,1.55,1.12)],
                 [0,0,4 if near>0 else 1])
    loft('x','body',[(-6.3,10.2,0,1.4,1.4),(-4.7,10,0,3.45,2.9),(-1,10,0,3.8,3.1),
                     (4,10.4,0,3.5,2.9),(6.3,11.4,0,2.65,2.35)],[FUR]*4)
    loft('x','bib',[(4.5,10.6,0,3.25,2.85),(6.2,11.1,0,4.25,3.2),
                    (7.8,12,0,2.65,2.2)],[7,7])
    for side in (-1,1):
        x,z=8.25-side*1.58,side*1.85
        loft('y','ear',[(x+.3,16.2,z,2.03,1.34),(x,19.5,z,.98,.86),
                        (x-.45,21.8,side*2.55,.19,.2)],[5,0])
    cheek=(7,7,3,4,5,6,6,5,4,3,7,7)
    loft('x','head',[(5.25,14.9,0,2.3,1.65),(7.65,14.9,0,3.95,3.8),
                     (10.45,14.85,0,3.2,3.3),(12,13.8,0,1.8,1.9),
                     (14.2,13.6,0,.97,.9)],[cheek,cheek,cheek,7])
    for side in (-1,1):
        loft('x','eye',[(10.1,15.47,side*2.55,.6,.58),(10.95,15.47,side*2.5,.94,.9),
                        (11.55,15.47,side*2.35,.6,.63)],[0,0])
    loft('x','nose',[(13.35,13.74,0,1.,1.02),(14.95,13.93,0,.9,.86)],[0])
    return tuple(points),tuple(faces)


POINTS,FACES=_fox()


def _turn(tick):
    if type(tick)!=int or not 0<=tick<=END:
        raise ValueError('Expected an integer tick from 0 to 120')
    if tick==END:
        return 0.,1.
    a=pi*tick/(2*END)
    return cos(a),sin(a)


def project(p,tick):
    """Rotate about +Y toward the viewer, then map to screen x, height, depth."""
    x,y,z=p
    c,s=_turn(tick)
    depth=x*s+z*c
    return (x*c-z*s,y-depth/5,depth)


def _raster(tick,scale):
    # Pixel centres, one sample per cell, nearest surface wins. No antialiasing.
    w,h=WIDTH*scale,HEIGHT*scale
    screen=[]
    for p in POINTS:
        x,y,z=project(p,tick)
        screen.append((w/2+scale*x,h-scale*y,z))
    indices=[CLEAR]*(w*h)
    depth=[float('-inf')]*(w*h)
    for a,b,c,shade,_ in FACES:
        x,y,z=screen[a]
        bx,by,bz=screen[b]
        cx,cy,cz=screen[c]
        u,v=bx-x,by-y
        l,m=cx-x,cy-y
        det=u*m-v*l
        if abs(det)<1e-10:
            continue
        left=max(0,floor(min(x,bx,cx)))
        right=min(w,ceil(max(x,bx,cx)))
        for j in range(max(0,floor(min(y,by,cy))), min(h,ceil(max(y,by,cy)))):
            dy=j+.5-y
            for i in range(left,right):
                dx=i+.5-x
                p=(dx*m-dy*l)/det
                q=(u*dy-v*dx)/det
                if min(p,q,1-p-q)<-1e-9:
                    continue
                at=j*w+i
                here=z+(bz-z)*p+(cz-z)*q
                if here>depth[at]+1e-9:
                    depth[at]=here
                    indices[at]=shade
    return tuple(indices)


@lru_cache(None)
def _side(scale):
    return _raster(0,scale)


def _card(tick):
    # Inverse-project to a rigid, two-sided cutout at local z=0. Never billboard it.
    c,s=_turn(tick)
    w,h=2*WIDTH,2*HEIGHT
    out=[CLEAR]*(w*h)
    if c:
        side=_side(2)
        for i in range(w):
            x=(i+.5-w/2)/c
            # At 60 degrees the source column boundary may be exact. Ties
            # select the increasing index, regardless of a last-bit cosine error.
            u=floor(x+w/2+1e-9)
            if 0<=u<w:
                for j in range(h):
                    v=floor(j+.5-x*s/5+1e-9)
                    if 0<=v<h:
                        out[j*w+i]=side[v*w+u]
    return tuple(out)


def frame(case,tick):
    """JSON-ready indices, row zero at the top. CLEAR means no surface, not a fifth ink."""
    if case not in CASES:
        raise ValueError('Unknown fox stage')
    _turn(tick)
    t=tick if case in ('card','solid') else 0
    scale=1 if case in ('gray','palette','shade') else 2
    w,h=WIDTH*scale,HEIGHT*scale
    palette=GRAY if case=='gray' else COLOURS if case=='palette' else SHADES
    ids=(_card(t) if case=='card' else _raster(t,scale) if t else _side(scale))
    if len(palette)==4:
        ids=tuple(COARSE[n] if n!=CLEAR else CLEAR for n in ids)
    hits=Counter(ids)
    count=w*h-hits[CLEAR]
    return dict(case=case,tick=tick,yaw=90*t/END,width=w,height=h,palette=list(palette),
                indices=list(ids),counts=[hits[n] for n in range(len(palette))],covered=count,
                deck=[list(project(p,t)) for p in DECK])


def report():
    stages={}
    for name in CASES[:4]:
        f=frame(name,0)
        stages[name]=dict(grid=[f['width'],f['height']],covered=f['covered'],
                          palette=f['palette'],counts=f['counts'])
    compare=[]
    for t in (0,40,60,80,120):
        a,b=frame('card',t),frame('solid',t)
        compare.append(dict(tick=t,yaw=a['yaw'],card=a['covered'],solid=b['covered']))
    gray,paint,shade,fine=[frame(case,0) for case in CASES[:4]]
    zoom=[shade['indices'][j//2*WIDTH+i//2] for j in range(2*HEIGHT) for i in range(2*WIDTH)]
    return dict(hz=HZ,end=END,vertices=len(POINTS),triangles=len(FACES),
                stages=stages,sameIndices=gray['indices']==paint['indices'],
                sameMask=all((x==CLEAR)==(y==CLEAR) for x,y in zip(paint['indices'],shade['indices'])),
                furLevels=[2,6],changedFromZoom=sum(a!=b for a,b in zip(zoom,fine['indices'])),
                zoomCovered=sum(i!=CLEAR for i in zoom),
                cellsPerCoarseCell=fine['width']*fine['height']//(WIDTH*HEIGHT),
                orbit=compare,unit='Sampled fox cells only. Empty cells use a separate mask.')
