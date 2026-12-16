"""Room rig. World +z is screen up on the plan. The audio listener never rotates."""
from math import atan2,cos,degrees,dist,pi,radians,sin
from portal098 import KEYS,EAR,DOOR,path,approach
from notes098 import DEMO,tail

SCENES=[[2,2],[3,3],[4,5],[6,7],[8,8],[10,11],[12,13],[14,14],[15,15],[16,16],[17,18],[19,19],[20,21],[23,24],[25,25],[26,27],[28,29],[30,31],[32,32],[33,33],[34,35],[36,37],[38,38],[40,40],[41,41],[42,42],[43,43],[44,44],[45,46],[47,47],[48,49],[51,52],[53,53],[54,55],[56,57],[59,60],[61,62],[63,63],[64,66],[67,68],[69,69]]
VIEWS={i:j for j,(a,b) in enumerate(SCENES,1) for i in range(a,b+1)}
WALK={60:(0.,.22),61:(.22,.40),62:(.40,.51),63:(.51,.85),64:(.85,1.)}
BODY={i:(56 if i in WALK or i in (13,25,27,29,32,42,43,45,67,68) else 36) for i in VIEWS}
TICKS={i:v+tail(i) for i,v in BODY.items()}


def ease(t):
    t=min(1.,max(0.,t))
    return t*t*(3.-2.*t)


def strike(i,tick):
    # Tick BODY+1 is the first frame after the spoken demonstration.
    k=tick-BODY[i]-8
    if i not in DEMO or k<0:
        return -1,-1
    j,k=divmod(k,55)
    return j,k


def movement(i,t,j):
    if i in WALK:
        a,b=WALK[i]
        u=a+(b-a)*ease(t)
        blend=ease(t*6)*ease(6*(1-t))
    else:
        u=1. if i in (65,66,68) or (i==69 and j==1) else 0.
        blend=0.
    x,z=approach(u)
    level=path((x,z))
    corner=approach(.5)
    # The body turns as it walks. The plan arrow is the listening axis, not the gait.
    heading=degrees(atan2(4.2,1.6))*(1-ease((u-.465)/.07))+degrees(atan2(.6,4.4))*ease((u-.465)/.07)
    distance=dist(EAR,(x,z)) if u<=.5 else dist(EAR,corner)+dist(corner,(x,z))
    return u,level,dict(id=0,x=x,y=z,angle=heading*blend,phase=distance/1.42,
                        blend=blend,color=0x47e4ff)


def camera(i,t,u):
    if i in (2,3):
        yaw=-16+13*ease((i-2+t)/2)
        pitch=38+7*ease((i-2+t)/2)
    elif i>=59:
        yaw=-10+14*u
        pitch=47-5*u
    elif i in (40,41,42,43,44):
        yaw=13-19*ease((i-40+t)/5)
        pitch=44
    elif i in (25,26,27,28,29,30,31,32,33,34,35):
        yaw=0
        pitch=56
    else:
        yaw=-7
        pitch=45
    return [pitch,yaw,14.8,.47,.53,0.],[90,0,14.,.5,0.,0.]


def route(i,t):
    # 1 = straight, 2 = blocked, 3 = to edge, 4 = via edge, 5 = reverse bearing.
    if i<4:return 4,1.
    if i<=8:return 1,ease(t) if i==6 else 1.
    if i<=11:return 1,1.
    if i<=14:return 2,ease(t) if i==13 else 1.
    if i<42:return 0,0.
    if i==42:return 3,ease(t)
    if i==43:return 4,ease(t)
    if i in (45,46,47,48,49):return 5,ease(t) if i==45 else 1.
    return 4,1.


def pose(i,tick):
    if i not in VIEWS or type(tick) is not int or not 0<=tick<=TICKS[i]:
        raise ValueError("Outside the room demonstration")
    v=VIEWS[i]
    t=min(1.,tick/BODY[i])
    j,k=strike(i,tick)
    u,p,person=movement(i,t,j)
    wall=1. if i<4 or i>=10 else 0.
    opening=1. if i<4 or i>=23 else 0.
    code,portion=route(i,t)
    a,b=camera(i,t,u)
    markers=[KEYS[0],0.,KEYS[1],person['x'],0.,person['y'],DOOR.left,0.,0.]
    press=sin(pi*min(1.,(k+1)/16)) if 0<=k<16 else 0.
    note=DEMO[i][j] if j>=0 else None
    return dict(id=i,view=v,step=TICKS[i],tick=tick,setup=1+int(wall)+int(opening),
                time=i+tick/TICKS[i],wall=wall,opening=opening,route=code,portion=portion,
                reach=u,via=len(p.points)==3,metres=p.metres,bearing=p.bearing,bend=p.bend,
                pan=p.pan,cutoff=p.cutoff,level=p.level,position=t,beat=k,repeat=j,
                hz=note.hz if note else 0.,press=press,people=[person],marks=markers,
                above=a,below=b)


def tick_for(i,local,count,start,stop):
    # Spoken portion stretches between measured cues. Sound and key use a 1:1 clock.
    end=count-tail(i)
    if not (0<=local<count and 0<=start<stop<end and stop-start>=BODY[i]):
        raise ValueError('No room for an unclipped demonstration')
    if local>=end:
        return BODY[i]+1+local-end
    return BODY[i]*max(0,min(stop-start,local-start))//(stop-start)


def markers(s,k):
    return [s['marks'][i:i+3]for i in (0,3,6)]


def project(cam,pos,panel):
    pitch,yaw,span,*focus=cam
    a,b=radians(pitch),radians(yaw)
    x,y,z=(v-f for v,f in zip(pos,focus,strict=True))
    h=cos(b)*x-sin(b)*z
    v=cos(a)*y+sin(a)*(sin(b)*x+cos(b)*z)
    return 540+h*1080/span,270+540*panel-v*1080/span


def testposes():
    for i,last in TICKS.items():
        body=BODY[i]
        samples={0,body//4,body//2,body*3//4,body,last}
        for j,_ in enumerate(DEMO.get(i,[])):
            samples.update((body+8+55*j,body+15+55*j))
        for tick in sorted(samples):
            yield pose(i,tick)
