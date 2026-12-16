"""Camera, physical bins and examples shared by Unity and the labels."""
from math import cos, sin, radians
from odds099 import PAGES as VIEWS, visible, GEMS, region

SCENES=[[min(ids),max(ids)] for j in range(1,42)
        if (ids:=[i for i,v in VIEWS.items() if v==j])]
TICKS={i:36 for i in VIEWS}

# Moving the presenter from one example to the next gives an unbroken path.
POSES={2:-4.,3:-4.,7:-4.,8:-3.,9:-3.,10:-4.,11:-4.,12:-4.,13:-3.1,14:-2.,15:-1.,16:-2.,17:-3.,18:-4.,
       19:-4.,20:-4.,21:-3.,23:-4.,24:-4.,25:-3.,26:-2.,27:-1.,28:-1.,29:-2.,30:-3.,31:-4.,
       32:-4.,33:-4.,34:-3.,35:-2.,36:-3.,37:-4.,38:-3.,39:-2.,40:-2.,41:-3.,42:-4.,43:-4.}
KINDS=['fish','junk','treasure']
COLORS=[0x3fbcff,0xe9724f,0xffcf38]
XPOS=[-2.5, .35, 3.2]
SLOT=[-3.84,-1.92,0.,1.92,3.84]
HELD={2:2,3:3,9:0,13:1,14:2,15:3,20:1,21:2,24:1,25:2,26:3,28:3,32:3,33:3,34:2,35:3,37:2,38:3,40:3,43:2,
      63:2,64:1,65:3,66:1,67:2,68:2,69:2,70:3,71:3,72:3,73:3,74:3,75:1,76:1}

def ease(t):
    t=min(1.,max(0.,t))
    return t*t*(3-2*t)


def state(i):
    if i in (4,5) or 45<=i<=49:return 2  # stone, then reveal
    if 50<=i<=58:return 3               # five equal slots
    if 67<=i<=74:return 4               # paired tickets
    if i>=75:return 5
    return 1


def table_point(ticket):
    if not 1<=ticket<=100:raise ValueError(ticket)
    row,col=divmod(ticket-1,10)
    return [-3.+(col-4.5)*.54,0.,(4.5-row)*.54]


def presenter(i,t):
    a=POSES.get(i-1,-4.)
    b=POSES.get(i,-4.)
    progress=ease(t)
    blend=ease(6*t)*ease(6*(1-t)) if a!=b else 0.
    facing=90 if b>a else 270
    return dict(id=0,x=a+(b-a)*progress,y=1.22,angle=180+(facing-180)*blend,
                phase=abs(b-a)*progress/1.42,blend=blend,color=0x8dfbd6)


def pose(i,tick):
    if i not in VIEWS or type(tick) is not int or not 0<=tick<=TICKS[i]:
        raise ValueError('Outside the ticket demonstration')
    t=tick/TICKS[i]
    setup=state(i)
    data=visible(i)
    focus=HELD.get(i,0)
    active={51:0,52:5,53:2,54:2,55:2,56:5,57:5,58:1}.get(i,0)
    if i==52:active=min(5,1+int(5*t))
    show=ease(t*1.65)
    opening=ease(t) if i in (5,48) else float(i in (49,75,76))
    regions=region(i) if setup==4 else []
    if setup==3:
        top=[[x,.68,-.72]for x in (-3.84,0.,3.84)]
        bottom=[[x,0.,1.15]for x in (-3.84,0.,3.84)]
    else:
        top=[[x,.88,-.67] for x in XPOS]
        bottom=[table_point(j) for j in (1,62,94)]
    yaw=-6+9*ease((i-2+t)/2) if i in (2,3) else 0
    if 45<=i<=49:yaw=9-13*ease((i-45+t)/5)
    above=[27,yaw,12.2,0.,.8,0.]
    below=[90,0,12.2,.0,0.,0.]
    return dict(id=i,view=VIEWS[i],step=TICKS[i],tick=tick,setup=setup,route=focus,
                time=i+t,position=t,portion=show,lift=opening,active=active,amounts=list(GEMS),
                boxes=[v for box in regions for v in box],people=[presenter(i,t)],
                marks=[v for m in top+bottom for v in m],above=above,below=below,**data)


def tick_for(i,local,count,start,stop):
    if not (0<=local<count and 0<=start<stop<count and stop-start>=TICKS[i]):
        raise ValueError('No room for the full motion')
    return TICKS[i]*max(0,min(stop-start,local-start))//(stop-start)


def markers(s,k):
    return [s['marks'][j:j+3]for j in range(9*k,9*k+9,3)]


def testposes():
    for i,last in TICKS.items():
        for tick in (0,last//4,last//2,last*3//4,last):yield pose(i,tick)


def project(cam,pos,panel):
    pitch,yaw,span,*focus=cam
    a,b=radians(pitch),radians(yaw)
    x,y,z=(v-f for v,f in zip(pos,focus,strict=True))
    h=cos(b)*x-sin(b)*z
    v=cos(a)*y+sin(a)*(sin(b)*x+cos(b)*z)
    return 540+h*1080/span,270+540*panel-v*1080/span
