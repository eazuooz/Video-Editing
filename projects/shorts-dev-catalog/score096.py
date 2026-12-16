"""A path-driven wooden cart, two spring supports and a contact-driven comparison."""
from math import cos,sin,pi,atan2,radians
from rail096 import drive,push,ride,roll,supports,floor,HALF_BASE as AX,LOOP,RADIUS
SCENES=[[2,3],[4,5],[6,6],[8,8],[9,10],[11,11],[12,13],[14,15],[16,17],[19,19],[20,21],[22,22],[23,24],[25,25],[26,27],[29,30],[31,31],[32,33],[34,35],[36,36],[37,38],[39,39],[40,40],[41,42],[44,45],[46,47],[48,49],[50,50],[51,52],[53,54],[55,55],[56,57],[58,59],[60,60],[61,62],[63,63],[64,64],[65,65],[66,67],[68,69],[71,72],[73,74],[75,76]]
VIEWS={i:j for j,(a,b) in enumerate(SCENES,1) for i in range(a,b+1)}
TICKS={i:(64 if v in (1,2,3,5,10,11,13,14,15,18,20,21,22,24,25,26,29,30,32,36,37,38,39,40,41,42,43) else 40)
       for i,v in VIEWS.items()}
RIDE=list(ride(180))


def ease(t,a=0,b=1):
    u=min(max((t-a)/(b-a),0),1)
    return u*u*(3-2*u)


def project(cam,pos,panel):
    pitch,yaw,span,*focus=cam
    a,b=radians(pitch),radians(yaw)
    x,y,z=(v-f for v,f in zip(pos,focus,strict=True))
    h=cos(b)*x-sin(b)*z
    v=cos(a)*y+sin(a)*(sin(b)*x+cos(b)*z)
    return 540+h*1080/span,270+540*panel-v*1080/span


def spline(x):
    # C1 polynomial pieces through the left, middle and right guide marks.
    u=min(1.,abs(x)/5.)
    height=3*u*u-2*u*u*u
    slope=(6*u-6*u*u)/5
    return 2*height-1,atan2((2 if x>=0 else -2)*slope,1)


def curve(x,v):
    return spline(x) if v in (10,11,16,17,18) else (0.,0.)


# The length table is shared with the shot's motion and wheel rotation.
ARC=[0.]
for j in range(1,1001):
    q=j/100-5
    ARC.append(ARC[-1]+(.0001+(spline(q)[0]-spline(q-.01)[0])**2)**.5)


def rail_x(d):
    from bisect import bisect_right
    if not 0<=d<=ARC[-1]:
        raise ValueError("Outside spline table")
    j=min(999,bisect_right(ARC,d)-1)
    return -5+.01*(j+(d-ARC[j])/(ARC[j+1]-ARC[j]))


def pose(i,tick):
    v=VIEWS[i]
    if type(tick) is not int or tick<0 or tick>TICKS[i]:
        raise ValueError("Invalid cart tick")
    a,b=SCENES[v-1]
    t=(i-a+tick/TICKS[i])/(b-a+1)
    u=ease(t,.04,.94)
    x=-2.5+5*u
    travel=x+2.5
    spin=roll(travel)
    rear=front=tail=head=0.
    nextx=nextz=nextangle=0.
    at=0
    lift=0.
    force=mass=velocity=0.
    fraction=0.
    x2=x
    theta2=spin
    if v in (1,43):
        spin=roll(min(travel,.95)) if v==1 else 0.
    elif v==2:
        x=x2=-2.5+2.45*u
        travel=x+2.5
        spin=theta2=roll(travel)
    elif v==3:
        x=x2=-.05+2.15*u
        travel=x+2.5
        spin=theta2=roll(travel)
    elif v==4:
        x=-2.5
        spin=travel=0.
    elif v==5:
        x=-2.5+5*ease(t,.35,.96)
        travel=x+2.5
        spin=0.
    elif v in (6,7,8,9):
        x=0.
        spin=travel=0.
        if v==9:
            rear=front=tail=head=.36*u
        else:
            rear,front=supports(x)
            if v==6:front*=u
            tail,head=rear,front
    elif v in (10,11,16,17,18):
        travel=3.55+5.55*u if v==18 else 1.45+7.7*u
        if v in (16,17):travel=ARC[-1]/2
        x=rail_x(travel)
        if v==18:
            nextx=rail_x(travel-3.48)
            nextz,nextangle=spline(nextx)
        spin=roll(travel) if v>=16 else 0.
    elif v==12:
        spin=0.
    elif v in (13,14,15):
        travel=LOOP*u*(.5 if v==14 else 1.)
        x=-LOOP*.5+travel
        spin=roll(travel)
    elif v in (19,20):
        x=-2+2.05*u if v==19 else .05
        travel=x+2
        spin=roll(travel)
    elif v in (21,22,23,24,25,26,29,30):
        first,stop={21:(18,75),22:(22,46),23:(22,39),24:(23,55),
                    25:(92,135),26:(117,175),29:(22,48),30:(25,47)}[v]
        at=round(first+(stop-first)*t)
        x,(rear,front),(tail,head)=RIDE[at]
        if v in (21,29,30):tail,head=rear,front
        travel=x+2
        spin=roll(travel)
    elif v in (28,31,32,33,34,35):
        travel=0.
        x=x2=-1.92 if v in (28,35) else 0.
        spin=theta2=0.
        if v==32:
            lift=.46
            spin=4*pi*t
        if v in (33,34):force=100.
    elif v==36:
        x=x2=-1.92+4*u
        travel=4*u
        spin=theta2=roll(travel)
    elif v in (37,38,39,40,42):
        fraction={37:.42*u,38:.42+.58*u,39:ease(t,.33,.92),40:1.,42:u}[v]
        force=100.
        mass=50.
        travel,velocity,spin=push(2*fraction,mass,force)
        other,_,theta2=push(2*fraction,2*mass,force)
        x,x2=travel-1.92,other-1.92
    elif v==41:
        travel=12*t
        x=-3.2+travel
        spin=roll(travel)
    z,heading=curve(x,v)
    if v==10:heading=0.
    # Upper follows the cart. Lower holds a fixed scale or magnifies a contact.
    bend=v in (10,11,16,17,18)
    bump=v in (6,7,8,19,20,21,22,23,24,25,26,29,30)
    rigid=v in (2,3,35,36,37,38,39,40,42)
    zoom=v in (12,13,14,15,31,32,33,34)
    if bend:
        cam=[45+20*t,-8,13.8,0,.7,0]
        low=[90,0,13.4,0,0,0]
    elif bump:
        cam=[13,-8,8.8,x,1.16,0]
        low=[0,0,6.2,x,1.08,0]
        if v in (25,26):low=[0,0,4.6,x-AX,1.15,0]
    elif rigid:
        cam=[11,-4,10.,0,1.1,0]
        low=[11,-4,10.,0,1.1,0]
    elif zoom:
        cam=[10,0,8.6,x,1.22,0]
        low=[0,0,4.2,x+AX,.53+lift*.6,0]
    else:
        cam=[14,-9+4*t,9.8,x if v!=41 else 0,1.18,0]
        low=[8,0,10.4,0,1.2,0]
        if v in (4,5,27):low=[70,0,10.4,0,.1,0]
    if v==27:
        fraction=travel/5
    return dict(id=i,view=v,tick=tick,t=t,step=at,x=x,z=z,heading=heading,angle=spin,
                lift=lift,travel=travel,rear=rear,front=front,tail=tail,head=head,
                other=x2,spin2=theta2,backX=nextx,backZ=nextz,backAngle=nextangle,
                force=force,mass=mass,speed=velocity,fraction=fraction,
                above=cam,below=low,dual=int(rigid),bend=int(bend),bump=int(bump))


def markers(s,k):
    v=s['view']
    if v==41:
        return [[-.95,0,0],[0,.45,0],[.95,0,0]]
    if v in (16,17):
        return [[-4.,0,spline(-4.)[0]],[0,0,-1.],[4.,0,spline(4.)[0]]]
    x=s['other'] if k and s['dual'] else s['x']
    yaw=s['heading']
    z=s['z']
    front=[x+AX*cos(yaw),RADIUS+s['front']+s['lift'],z+AX*sin(yaw)]
    rear=[x-AX*cos(yaw),RADIUS+s['rear']+s['lift'],z-AX*sin(yaw)]
    bed=[x,1+(s['head']+s['tail'])/2+s['lift'],z]
    if k and v in (12,13,14,15,31,32,33,34):
        h=front[1]
        return [front,[front[0]+.24*sin(s['angle']),h+.24*cos(s['angle']),-.72],[front[0],0,0]]
    if k and v in (25,26):
        return [rear,[rear[0],1+s['tail'],0],[rear[0],.68+s['rear'],0]]
    return [rear,bed,front]


def testposes():
    for i,last in TICKS.items():
        for tick in (0,last//4,last//2,last*3//4,last):
            yield pose(i,tick)
