"""197. A survey trolley runs from a greenhouse to an inclined snowfield rail.

World XYZ metres, Y up. Each outward-facing door frame is right handed.
This teaching rig has static doors and an aligned, motor-driven carriage.
It does not predict the implementation of any game or simulate free flight.
"""
from math import isfinite, sqrt
from typing import NamedTuple


class Door(NamedTuple):
    origin: tuple
    right: tuple
    up: tuple
    normal: tuple


HZ,END=60,96
SPEED=3.
STEP_CM=5
HALF_LENGTH,HALF_WIDTH=60,30       # trolley half sizes in cm
DOOR_WIDTH,LOW_WIDTH=200,100
HALF_HEIGHT=1.5                    # doorway half height in m
MARKS=(50,30,10,-10,-30,-50)      # local longitudinal offsets in cm, nose first
C=sqrt(3)/2
X,Y,Z=(1.,0.,0.),(0.,1.,0.),(0.,0.,1.)
A=Door((0.,1.5,0.),(-1.,0.,0.),Y,(0.,0.,-1.))
B=Door((8.,3.,5.),(0.,0.,-1.),(-.5,C,0.),(C,.5,0.))


def _number(x):
    return type(x) in (int,float) and isfinite(x)


def _vec(v):
    if not isinstance(v,(tuple,list)) or len(v)!=3 or not all(map(_number,v)):
        raise ValueError('Expected three finite coordinates')


def _dot(a,b):
    return sum(x*y for x,y in zip(a,b,strict=True))


def _sub(a,b):
    return [x-y for x,y in zip(a,b,strict=True)]


def _world(door,r,u,n):
    return [o+r*x+u*y+n*z for o,x,y,z in zip(*door,strict=True)]


def turn(vector,src=A,dst=B):
    """Rotate a free vector. The half turn around local up reverses right and normal."""
    _vec(vector)
    r,u,n=-_dot(vector,src.right),_dot(vector,src.up),-_dot(vector,src.normal)
    return [r*x+u*y+n*z for x,y,z in zip(dst.right,dst.up,dst.normal,strict=True)]


def transfer(point,src=A,dst=B):
    """Move a position, including the different door origins."""
    _vec(point)
    delta=turn(_sub(point,src.origin),src,dst)
    return [o+v for o,v in zip(dst.origin,delta,strict=True)]


def camera(eye,forward=Z,up=Y):
    _vec(eye)
    _vec(forward)
    _vec(up)
    if max(abs(_dot(forward,up)),abs(_dot(up,up)-1),abs(_dot(forward,forward)-1))>1e-9:
        raise ValueError('Expected orthonormal camera axes')
    x,y,z=forward
    a,b,c=up
    return dict(eye=list(eye),right=[b*z-c*y,c*x-a*z,a*y-b*x],
                up=list(up),forward=list(forward))


def linked(cam):
    return camera(transfer(cam['eye']),turn(cam['forward']),turn(cam['up']))


def project(cam,point):
    """Square 1080 reference, 90 degree vertical field of view. Top-left pixels."""
    _vec(point)
    v=_sub(point,cam['eye'])
    d=_dot(v,cam['forward'])
    if d<=0:
        return None
    return [540+540*_dot(v,cam['right'])/d,540-540*_dot(v,cam['up'])/d,d]


def sight(eye_x=0.,target=(0.,0.,3.)):
    """Sight line to a target specified in B's door frame. Clip at both the
    aperture and the exit plane. A point behind B cannot appear through A.
    """
    _vec(target)
    if not _number(eye_x) or abs(eye_x)>2:
        raise ValueError('Outside the test camera track')
    norm=sqrt(9+eye_x**2)
    source=camera([eye_x,1.5,-3.],[-eye_x/norm,0.,3/norm])
    remote=linked(source)
    point=_world(B,*target)
    image=project(remote,point)
    proxy=transfer(point,B,A)
    hit=exit_hit=None
    x,y,z=target
    if z>=0:
        # The aperture lies three axial metres from the viewer. Use the
        # same ray parameter on the far side. Exact plane ties are included.
        f=3/(3+z)
        u=(1-f)*eye_x+f*x
        v=f*y
        hit=[u,1.5+v,0.]
        exit_hit=transfer(hit)
    if z<0:
        cut='behindExit'
    elif abs(u)>DOOR_WIDTH/200 or abs(v)>HALF_HEIGHT:
        cut='wall'
    elif image is None or not (0<=image[0]<1080 and 0<=image[1]<1080):
        cut='offscreen'
    else:
        cut='visible'
    return dict(camera=source,virtual=remote,target=point,proxy=proxy,
                entryHit=hit,exitHit=exit_hit,pixel=image,cut=cut,visible=cut=='visible')


def fits(offset_cm,width_cm):
    """The trolley is centred vertically. Exact horizontal edge contact fits."""
    if (type(offset_cm)!=int or type(width_cm)!=int or not 0<=width_cm<=DOOR_WIDTH
            or abs(offset_cm)>100):
        raise ValueError('Expected integer centimetres in the door test')
    return 2*(abs(offset_cm)+HALF_WIDTH)<=width_cm


def frame(tick,width_cm=DOOR_WIDTH,offset_cm=40):
    """60 Hz snapshot. Clip each copy at the common plane during transit.

    The underlying object switches once at centre crossing. A marker exactly
    on the cut belongs to B only. A blocked trolley stops at nose contact.
    """
    if type(tick)!=int or not 0<=tick<=END:
        raise ValueError('Expected tick 0..96')
    clear=fits(offset_cm,width_cm)
    requested=STEP_CM*(tick-48)
    stopped=not clear and requested>=-HALF_LENGTH
    zcm=-HALF_LENGTH if stopped else requested
    offset=offset_cm/100
    z=zcm/100
    a=[offset,1.5,z]
    b=transfer(a)
    velocity=[0.,0.,0. if stopped else SPEED]
    # The sight camera sits above the centre axle, aligned with the rail.
    source=camera([offset,2.25,z])
    remote=linked(source)
    switched=zcm>=0
    body=camera(b,turn(Z),turn(Y)) if switched else camera(a)
    slices=[]
    for key,lo,hi in [('A',-60,min(60,-zcm)),('B',max(-60,-zcm),60)]:
        if hi<=lo:
            continue
        centre=[offset,1.5,(zcm+(lo+hi)/2)/100]
        ids=[i for i,p in enumerate(MARKS,1) if (p+zcm<0)==(key=='A')]
        slices.append(dict(side=key,loCm=lo,hiCm=hi,lengthCm=hi-lo,marks=ids,
                           centre=centre if key=='A' else transfer(centre)))
    return dict(tick=tick,seconds=tick/HZ,widthCm=width_cm,offsetCm=offset_cm,
                fits=clear,stopped=stopped,owner='B' if switched else 'A',
                handoff=switched and requested==0,centreCm=zcm,
                a=a,b=b,slices=slices,position=body['eye'],forward=body['forward'],
                up=body['up'],right=body['right'],velocity=turn(velocity) if switched else velocity,
                eye=remote if switched else source,source=source,virtual=remote)


def report():
    def lengths(t):
        parts={p['side']:p['lengthCm'] for p in frame(t)['slices']}
        return [parts.get('A',0),parts.get('B',0)]
    def vector(v):
        return [round(x,6) for x in v]
    k=(36,37,48,59,60)
    widths=(0,LOW_WIDTH,DOOR_WIDTH)
    views=[sight(x) for x in (-1.2,0.,1.2)]
    return dict(hz=HZ,end=END,yawDegrees=90,inclineDegrees=30,metresPerSecond=SPEED,
                bodyCm=[120,60],offsetCm=40,doorHeight=3.,widthsCm=list(widths),
                stoppedAt=[next((t for t in range(END+1) if frame(t,w)['stopped']),None)
                           for w in widths],
                ticks=list(k),splitCm=[lengths(t) for t in k],centreSwitch=48,
                marksAtSwitch=[p['marks'] for p in frame(48)['slices']],
                beforeVelocity=frame(47)['velocity'],afterVelocity=vector(frame(48)['velocity']),
                finalPosition=vector(frame(END)['position']),
                eyeX=[r['camera']['eye'][0] for r in views],
                apertureX=[r['entryHit'][0] for r in views],
                projectedX=[round(r['pixel'][0],3) for r in views],
                clipped=[sight(target=p)['cut'] for p in ((2.,0.,3.),(2.1,0.,3.),(0.,0.,-1.))],
                motorDriven=True,gameImplementationMeasured=False)
