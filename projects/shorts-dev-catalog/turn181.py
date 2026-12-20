"""Original village courier. Metres, +Y up, a 60 Hz clock and a square pinhole camera.

The four drawings are a design choice. Occlusion counts test opaque texel
centres in 3D, not framebuffer pixels. Nothing here emulates a specific game.
"""
from math import atan2, cos, degrees, hypot, isfinite, radians, sin

HZ,END=60,240
COLS,ROWS=14,20
DOT=.08
FOCAL=960.
SIZE=1080
AIM=.8
PITCH=.3  # vertical rise / horizontal distance
CASES=('fixed','billboard','turn','dolly','behind','ahead','overlay','orbit')
PALETTE=(0x192f40,0x186d78,0x51c9b2,0xe9af77,0xffd769,0xf5eee0,0x993d30,0xf37739)
# The backpack, work apron, lamp and two-tone cap distinguish the views.
CAP=(
    '.......44.....',
    '......444.....',
    '....000000....',
    '...02222210...',
    '..0222222110..',
)
FRONT=CAP+(
    '.000000000000.',
    '...03333330...',
    '...03033030...',
    '...03333330...',
    '....066660....',
    '...04444440...',
    '..0217777120..',
    '.032177771230.',
    '.030175571030.',
    '...01777710...',
    '...00000000...',
)
BACK=CAP+(
    '.000000000000.',
    '...06666660...',
    '...06666660...',
    '...00666600...',
    '....044440....',
    '...01111110...',
    '..0200000020..',
    '.032067760230.',
    '.030064460030.',
    '...00666600...',
    '...00000000...',
)
RIGHT=CAP+(
    '...0000000000.',
    '...06633330...',
    '...06633030...',
    '....06333330..',
    '...0044440....',
    '..066021110...',
    '..067021770...',
    '..064023070...',
    '..066030070...',
    '...0011770....',
    '....000000....',
)
ART={'front':FRONT,'left':tuple(r[::-1] for r in RIGHT),'back':BACK,'right':RIGHT}


def _angle(a):
    if type(a) not in (int,float) or not isfinite(a):
        raise ValueError('Expected a finite angle')
    t=radians(a%360)
    return round(sin(t),14),round(cos(t),14)


def picture(bearing,heading):
    """Angles increase from -Z towards +X. Left/right name the nose on screen."""
    _angle(bearing)
    _angle(heading)
    sector=int(((bearing-heading+45)%360)//90)
    return ('front','left','back','right')[sector]


def camera(yaw,radius=5.):
    """Dolly on the optical axis. The lens, pitch and target remain fixed."""
    if type(radius) not in (int,float) or not isfinite(radius) or radius<=0:
        raise ValueError('Expected a positive camera radius')
    s,c=_angle(yaw)
    f=1/hypot(1,PITCH)
    return dict(yaw=yaw,radius=radius,eye=[radius*s,AIM+radius*PITCH,-radius*c],
                right=[c,0.,s],up=[-PITCH*f*s,f,PITCH*f*c],
                forward=[-f*s,-PITCH*f,f*c])


def project(cam,p):
    """PNG x, y and positive optical-axis depth."""
    rel=[a-b for a,b in zip(p,cam['eye'],strict=True)]
    def along(k):
        return sum(a*b for a,b in zip(rel,cam[k]))
    z=along('forward')
    if not isfinite(z) or z<=0:
        raise ValueError('Point on or behind the camera')
    return [SIZE/2+FOCAL*along('right')/z,SIZE/2-FOCAL*along('up')/z,z]


def blocked(eye,target,box):
    """Closed box intersecting the open eye-to-texel segment. Tangency counts."""
    if box is None:
        return False
    start,stop=0.,1.
    for p,q,a,b in zip(eye,target,box['lo'],box['hi'],strict=True):
        if a>=b:
            raise ValueError('Invalid pillar')
        d=q-p
        if d==0:
            if not a<=p<=b:
                return False
        else:
            u,v=(a-p)/d,(b-p)/d
            start=max(start,min(u,v))
            stop=min(stop,max(u,v))
            if start>stop:
                return False
    return start<1 and stop>0


def _glyph(face,step):
    rows=[list(s) for s in ART[face]]+[list('.'*COLS) for _ in range(4)]
    if step is None:
        legs=[(4,0,1),(8,0,2)]
    else:
        # Four poses per stance. While the anchor advances one dot the planted
        # boot moves one dot back on the card, keeping the same ground contact.
        phase=step%4
        ink=1 if step%8<4 else 2
        legs=[(5+phase,int(phase!=0),3-ink),(9-phase,0,ink)]
    for col,lift,ink in legs:
        for r in range(16,19-lift):
            rows[r][col-1:col+1]=[str(ink),'0']
        rows[19-lift][col-1:col+2]=['0','6','6']
    return [''.join(s) for s in rows],legs[-1][0] if step is not None else None


def world(anchor,right,u,v):
    """Grid edges use u=0..14 left to right, v=0..20 top to bottom."""
    offset=(u-COLS/2)*DOT
    return [anchor[0]+right[0]*offset,(ROWS-v)*DOT,anchor[2]+right[2]*offset]


def frame(case,tick):
    """Width is the geometric projection of the bottom edge, even on a culled back.

    Screen coordinates include the depth at each corner. A walker advances a
    dot every five ticks, with the boot grounded until the next foot takes over.
    The pillar moves to the far side of the same path in the 'ahead' control.
    """
    if case not in CASES or type(tick)!=int or not 0<=tick<=END:
        raise ValueError('Expected a village case and integer tick 0..240')
    walk=case in ('behind','ahead','overlay')
    step=tick//5 if walk else None
    anchor=[(step-24)*DOT if walk else 0.,0.,0.]
    heading=90 if walk else 0
    yaw=0 if walk or case=='dolly' else tick*1.5
    radius=7-4*tick/END if case=='dolly' else 5.
    cam=camera(yaw,radius)
    eye=cam['eye']
    # Cylindrical billboard: spin about the vertical axis only. It remains
    # parallel to screen right as the courier crosses the road.
    angle=0 if case=='fixed' else yaw
    s,c=_angle(angle)
    right=[c,0.,s]
    normal=[s,0.,-c]
    side=(eye[0]-anchor[0])*s-(eye[2]-anchor[2])*c
    bearing=yaw if not walk else degrees(atan2(eye[0]-anchor[0],anchor[2]-eye[2]))
    face='front' if case in ('fixed','billboard') else picture(bearing,heading)
    rows,foot=_glyph(face,step)
    corners=[world(anchor,right,u,v) for u,v in ((0,ROWS),(COLS,ROWS),(COLS,0),(0,0))]
    screen=[project(cam,p) for p in corners]
    width=abs(screen[1][0]-screen[0][0])
    base=project(cam,anchor)
    height=base[1]-project(cam,world(anchor,right,COLS/2,0))[1]
    pillar=None
    if walk or case=='orbit':
        z=1.4 if case=='ahead' else -1.4
        pillar=dict(lo=[-.48,0.,z-.30],hi=[.48,2.20,z+.30])
    ink=[]
    covered=[]
    for j,row in enumerate(rows):
        for i,colour in enumerate(row):
            if colour=='.':
                continue
            key=j*COLS+i
            ink.append(key)
            if blocked(eye,world(anchor,right,i+.5,j+.5),pillar):
                covered.append(key)
    depth=case!='overlay'
    shown=len(ink)-(len(covered) if depth else 0) if side>0 else 0
    return dict(case=case,tick=tick,camera=cam,anchor=anchor,heading=heading,bearing=bearing,
                face=face,angle=angle,right=right,normal=normal,front=side>0,edge=side==0,
                corners=corners,screen=screen,base=base,width=width,height=height,
                support=None if foot is None else world(anchor,right,foot+.5,ROWS),
                rows=rows,pillar=pillar,depthTest=depth,opaque=len(ink),blocked=covered,visible=shown)


def report():
    def read(case,t):
        f=frame(case,t)
        return dict(tick=t,face=f['face'],front=f['front'],width=round(f['width'],3),
                    height=round(f['height'],3),opaque=f['opaque'],blocked=len(f['blocked']),
                    visible=f['visible'])
    shots={}
    for case in CASES:
        times=(0,60,120,180,240)
        if case in ('behind','ahead','overlay'):
            times=(0,75,120,165,240)
        if case=='turn':
            times=(0,29,30,60,90,120,150,180,210,240)
        if case=='orbit':
            times=(0,15,30,60,120,180,240)
        shots[case]=[read(case,t) for t in times]
    return dict(hz=HZ,end=END,unit='m',pixelMetres=DOT,card=[COLS,ROWS],lensPx=FOCAL,
                square=SIZE,walkHz=HZ//5,metresPerSecond=HZ/5*DOT,shots=shots,
                scope='Synthetic upright single-sided card. Visibility counts opaque texel centres, not output pixels.')
