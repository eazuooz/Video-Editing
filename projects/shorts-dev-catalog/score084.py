"""State playback for the ring puzzle. Every take reads actual integer states."""
from math import sin, cos, radians, pi, hypot
from rebound084 import trajectory, UNITS, gate, sparks, SENSOR, LAST
from rewind084 import History, pack

SCENES = [(2,3),(4,5),(6,8),(10,12),(13,15),(16,18),(19,20),(21,23),
          (24,26),(27,28),(29,31),(33,34),(35,36),(37,40),(42,43),(44,45),
          (46,47),(48,49),(50,51),(52,53),(55,56),(57,58),(59,60),(61,63),
          (64,65),(66,67),(68,70),(71,76),(77,78),(80,80),(81,82),(83,84)]
VIEWS = {i:v for v,(a,b) in enumerate(SCENES,1) for i in range(a,b+1)}
ENDS = {b for a,b in SCENES}
# The film uses recorded states even when it slows a close-up around a contact.
STEPS = {2:(120,0),3:(0,120),4:(120,0),5:(0,120),6:(0,14),7:(14,57),8:(57,120),
 10:(0,30),11:(30,90),12:(90,91),13:(30,30),14:(30,30),15:(30,47),
 16:(0,48),17:(48,57),18:(57,103),19:(117,76),20:(76,41),
 21:(0,60),22:(60,120),23:(120,180),24:(0,18),25:(18,59),26:(59,115),
 27:(0,16),28:(16,40),29:(40,48),30:(48,76),31:(76,100),
 33:(30,90),34:(90,90),35:(30,60),36:(60,90),37:(30,52),38:(52,78),39:(30,67),40:(67,90),
 42:(120,72),43:(72,74),44:(0,53),45:(53,90),46:(90,105),47:(105,0),
 48:(45,69),49:(69,81),50:(57,76),51:(57,76),52:(76,57),53:(57,76),
 55:(0,33),56:(33,73),57:(0,120),58:(120,180),59:(0,65),60:(65,65),
 61:(0,30),62:(30,42),63:(42,42),64:(0,0),65:(0,71),
 66:(92,120),67:(120,180),68:(0,61),69:(61,121),70:(121,180),
 71:(118,83),72:(83,37),73:(37,0),74:(0,39),75:(39,80),76:(80,120),
 77:(0,57),78:(57,120),80:(120,0),81:(0,54),82:(54,100),83:(100,0),84:(0,120)}
TICKS = {i:max(28,abs(b-a)) for i,(a,b) in STEPS.items()}
RAW = list(trajectory())
LOG = History(pack(RAW))
LOW = list(trajectory(5))
HIGH = [LOG.at(i) for i in range(LAST+1)]
assert RAW==HIGH
CHORD = [(HIGH[t][0],HIGH[30][1],4*UNITS,0,-1) for t in range(30,91)]
RING = (0.,SENSOR[1]/UNITS,0.)
def xyz(state,z=0.):
    return (state[0]/UNITS,state[1]/UNITS,z)

def flat(values):
    return [round(v,6) for p in values for v in p]

def pose(i,t):
    last=TICKS[i]
    if type(t) is not int or not 0<=t<=last:
        raise ValueError('Outside the line')
    view=VIEWS[i]
    start,end=STEPS[i]
    u=round(t/last,7)
    ease=u*u*(3-2*u)
    frame=round(start+u*(end-start))
    lo,hi=SCENES[view-1]
    span=(i-lo+u)/(hi-lo+1)
    replay=i in (35,36,39,40)
    lower=i in (27,28,29,30,31,81,82,83)
    # Before the button is pressed there is no launch velocity yet.
    if i==65:
        # Restore the chosen row in one lookup. Never interpolate the missing values.
        frame=0 if u<.32 else 71
    if i==80 and t>=last-3:
        frame=0
        state=(*RAW[0][:2],0,0,-1)
    elif replay:
        state=CHORD[frame-30]
    else:
        state=(LOW if lower else HIGH)[frame]
    pitch,yaw,scale,cx,cy=8.,0.,86.,0.,1.94
    if view in (1,2,3,6,7,8,9,10,11,15,16,17,21,22,26,27,28,29,30,31,32):
        yaw=9*sin(pi*(span-.5))
        pitch=10+5*sin(pi*span)
    if view in (18,19,20):
        scale,cy,pitch=155.,2.94,1.
    if view in (4,5,12,13,14):
        scale,cy,pitch=93.,2.,0.
    lines,balls,dots,marks=[],[],[],[]
    def path(pts,hue=1,r=.032):
        if len(pts)>1:
            lines.append(dict(xyz=flat(pts),hue=hue,r=r))
    def trace(states,a,b,hue=1,r=.032,z=.04):
        if b>a:
            path([xyz(states[k],z) for k in range(a,b+1,2)]+[xyz(states[b],z)],hue,r)
    def dot(p,hue=2,r=.083):
        marks.append(p)
        dots.extend([*p,hue,r])
    def ball(p,hue=1,r=.4):
        marks.append(p)
        balls.extend([*p,hue,r])
    def arrow(p,v,hue):
        x,y,_=p
        vx,vy=v
        z=-.23
        a,b=x+vx,y+vy
        length=hypot(vx,vy)
        k=.19/length
        path([(x,y,z),(a,b,z)],hue,.041)
        path([(a-k*(vx+vy*.65),b-k*(vy-vx*.65),z),(a,b,z),(a-k*(vx-vy*.65),b-k*(vy+vx*.65),z)],hue,.047)
    def base_path():
        trace(HIGH,0,120,0,.022,.22)
    p=xyz(state)
    ball(p,5 if replay or lower else 1)
    marks.append(RING)
    if view in (4,5):
        base_path()
        y=HIGH[30][1]/UNITS
        path([(-3.5,y,.14),(3.5,y,.14)],2,.023)
        if i>=11:
            dot(xyz(HIGH[30]),2,.135)
        if i>=12:
            dot(xyz(HIGH[90]),2,.135)
        if view==5:
            right=xyz(HIGH[120-frame])
            ball(right,3)
            if i>=14:
                size=(.74+.53*ease if i==14 else 1.27)
                for sign,position,hue in [(1,p,1),(-1,right,3)]:
                    arrow(position,(size,sign*size*state[3]/state[2]),hue)
    elif view in (12,13,14):
        for k in (30,90):
            dot(xyz(HIGH[k]),2,.135)
        if i==33:
            trace(HIGH,30,frame)
        if i==34:
            trace(HIGH,30,round(90-60*ease))
        if replay or view==14:
            path([xyz(CHORD[0]),xyz(CHORD[frame-30] if i==35 else CHORD[-1])],5,.04)
        if view==14:
            trace(HIGH,30,frame if i<39 else 90,1)
    elif view in (18,19,20):
        trace(HIGH,38,frame)
    elif view==29:
        for other,hue in [(max(0,frame-23),3),(max(0,frame-46),5)]:
            pos=xyz((HIGH if hue==3 else LOW)[other],.3 if hue==3 else -.51)
            ball(pos,hue,.25)
        trace(LOW,0,max(0,frame-46),5)
        trace(HIGH,0,frame)
    else:
        if view in (1,2,9,10,11,30,31,32):
            base_path()
        if view==32:
            trace(LOW,0,100,5,.026)
        if view in (16,17):
            path([(-4.85,0.,.7),(-4.85,3.52,.7)],2)
            path([(-5.08,3.52,.7),(-3.26,3.52,.7)],2)
        if view in (21,22,23,24,25):
            dot(xyz(HIGH[0]),2,.19)
            if i==59:
                dot(xyz(HIGH[max(0,frame-1)]),3,.14)
            if i==60:
                k=64 if u<.25 else 0
                path([xyz(HIGH[k]),p],2,.036)
                dot(xyz(HIGH[k]),2,.15)
        if view==24:
            arrow(xyz(HIGH[0]),(1,0),2)
            arrow(p,(1,0),1)
            if i>61:
                path([(p[0],.4,.2),(p[0],p[1],.2)],3,.03)
        if i==65:
            dot(xyz(HIGH[71]),3,.14)
        trace(LOW if lower else HIGH,0,min(100 if lower else 120,frame),5 if lower else 1)
    flash=sparks(frame,state[4])
    if view not in (18,19,20):
        flash=flash[::2]
    for x,y in flash:
        dot((x,y,-.46),4,.074)
    return dict(id=i,tick=t,view=view,step=frame,progress=u,phase=state[4],
                pitch=pitch,yaw=yaw,cx=cx,cy=cy,scale=scale,opening=gate(frame,state[4]),
                state=list(state),lines=lines,dots=dots,balls=balls,marks=flat(marks))

def project(s,point):
    x,y,z=point
    x-=s['cx']
    pitch,yaw=radians(s['pitch']),radians(s['yaw'])
    dx=x*cos(yaw)-z*sin(yaw)
    dy=y*cos(pitch)+(x*sin(yaw)+z*cos(yaw))*sin(pitch)-s['cy']
    return 540+dx*s['scale'],535-dy*s['scale']

def testposes():
    for i,last in TICKS.items():
        for t in sorted({0,last//4,last//2,3*last//4,last}):
            yield pose(i,t)
