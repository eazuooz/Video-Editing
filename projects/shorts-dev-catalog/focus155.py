"""An original tabletop harbour. World units are metres, +Y up, +Z away.
The CPU probes specify an orthographic camera and filter kernels, not a renderer.
"""
from math import floor

SIZE, SCALE, FPS = 1080, 64, 60
CASES = ('day','sun','night','lamp','focus','bloom','vignette','final')
# xmin, xmax, ymin, ymax, zmin, zmax. Flat roofs double as contrast probes.
BOXES = {
    'warehouse': (-4.5,-2,0,1.5,5.25,6.75),
    'trunk': (4.1,4.4,0,1.25,4.35,4.65),
    'crown': (3.5,5,1.25,2.5,3.75,5.25),
    'crate': (-4,-2,0,.75,-3.75,-2.25),
}
LAMP = (2.5,2.5,0)
# The red channel across the split paint stripe is 32 and 224 on all three.
# Use the same paint on the crate lid, coat and roof. Do not relight the probes.
PAINT = {'D':0x20435a,'L':0xe0a647,'W':0xf5e3bc,'H':0x995439,'S':0xd39978}
KEEPER = (
    '......DDD.......','....DDLLLD......','...DLLLLLLD.....','..DDDDDDDDDD....',
    '....HSSSSS......','....HSDSSDS.....','....HSSSSS......','.....WWWW.......',
    '....DDDDLLLL....','...DDDDDLLLLL...','...DDDDDLLLLL.D.',
    '..WDDDDDLLLLLWL.','..WDDDDDLLLLL.L.','...DDWWWWWWDD.D.',
    '...DDDDDLLLLL...','....DDD..DDD....','....DDD..DDD....',
    '....HHH..HHH....','...HHHH..HHHH...','...DDDD..DDDD...',
)
# An orthographic billboard, 12 native pixels per texel. Height is in its own plane.
def keeper(u,v):
    return (u,.6*v,.8*v)


def project(x,y,z):
    return [round(540+SCALE*x,6),round(540-SCALE*(.8*z+.6*y-1.5),6),
            round(12+.6*z-.8*y,6)]


PROBES = {'near':(-3,.75,-3),'middle':keeper(0,1.875),'far':(-3.25,1.5,6)}


def shadow(x,z,sun_x):
    """Intersect the ray toward (sun_x,1,1) from a ground sample with the solids."""
    for xmin,xmax,lo,hi,zmin,zmax in BOXES.values():
        lo,hi=max(lo,zmin-z),min(hi,zmax-z)
        if sun_x:
            a,b=(xmin-x)/sun_x,(xmax-x)/sun_x
            lo,hi=max(lo,min(a,b)),min(hi,max(a,b))
        elif not xmin<=x<=xmax:
            continue
        if hi>lo:
            return True
    return False


def road(x,z,lit):
    """Stylized night value, four-metre radius, no ambient-light measurement."""
    d2=(x-LAMP[0])**2+(z-LAMP[2])**2
    return round(24+144*max(0,1-d2/16)**2*lit,3)


def radius(depth,amount):
    return min(12,floor(abs(depth-12)*5*amount+.5))


def edge(radius_px):
    """Red channel at -4 and +4 across one vertical step after a square box filter."""
    def pixel(x):
        return sum(32 if x+k<0 else 224 for k in range(-radius_px,radius_px+1))/(2*radius_px+1)
    a,b=pixel(-4),pixel(4)
    return [round(a,3),round(b,3),round(b-a,3)]


def halo(dx,dy,amount):
    """Additive value before clipping. Only the 21 by 21 lamp core emits.
    Blur its binary emission mask with a normalized 41 by 41 square kernel.
    """
    def count(x):
        return max(0,min(10,x+20)-max(-10,x-20)+1)
    return round(192*amount*count(dx)*count(dy)/1681,3)


def shade(x,y,amount):
    return round(1-.30*amount*min(1,((x-540)**2+(y-540)**2)/480**2),6)


def frame(case,tick):
    """Pre-grade stripe, light and gain probes. Blur first, then add bloom,
    then multiply by the vignette. No gain is baked into the earlier probes.
    """
    if case not in CASES or type(tick) is not int or tick not in range(121):
        raise ValueError('unknown setup or time outside 0..120')
    u=tick/120
    daylight=case in ('day','sun')
    sun=2*u-1 if case=='sun' else -1
    lit=not daylight and case!='night'
    def strength(k):
        return 1 if case=='final' else u if case==k else 0
    focus,bloom,vignette=map(strength,('focus','bloom','vignette'))
    shadows={}
    for name in ('warehouse','crown'):
        xmin,xmax,_,h,zmin,zmax=BOXES[name]
        x,z=(xmin+xmax)/2,(zmin+zmax)/2
        shadows[name]=dict(probes=[[x+d*h,z-h] for d in (-1,1)],
                           topOnGround=[round(x-h*sun,6),z-h] if daylight else None,
                           sides=[72 if shadow(x+d*h,z-h,sun) else 180 for d in (-1,1)]
                                 if daylight else [])
    stripes={}
    for name,point in PROBES.items():
        pos=project(*point)
        r=radius(pos[2],focus)
        stripes[name]=dict(screen=pos,radius=r,red=edge(r))
    return dict(case=case,tick=tick,day=daylight,sun=[sun,1,1] if daylight else None,
                shadows=shadows,lit=lit,road=[road(2.5+d,0,lit) for d in (1,2,4)] if not daylight else [],
                focus=focus,bloom=bloom,vignette=vignette,stripes=stripes,
                added=[halo(d,0,bloom) if lit else 0 for d in (18,31)],
                gain=[shade(x,540,vignette) for x in (540,300,60)])


def report():
    return dict(fps=FPS,size=SIZE,pixelsPerMetre=SCALE,keeper=[16,20],lamp=project(*LAMP),
                roadOffsets=[1,2,4],haloOffsets=[18,31],gainX=[540,300,60],
                cases={k:frame(k,120) for k in CASES})
