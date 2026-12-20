"""Independent courtyard with two bells. 60 Hz, centimetres, X right and Z ahead.

Angles increase clockwise from +Z. The free camera keeps its heading. In focus,
left/right arc length and free travel use the same speed. The 30-tick camera
turn and 200 cm reach are choices for this model only.
"""
from math import atan2, cos, degrees, dist, hypot, radians, sin

FPS,END=60,120
ARENA,STEP,REACH=600,5,200
START=(0,-300)
BELLS={'A':(0,0),'B':(400,-300)}
CUES={'A':('amber','circle','low'),'B':('cyan','triangle','high')}
CASES=('select','free','orbit','approach','snap','switch')
TURN,SPAN=30,30
BACK,RISE,FOCAL=540,920,880
SAFE=(52,150,1028,930)


def choose(position,current=None):
    """First press chooses the nearest bell, ties by ID. Another press cycles."""
    if current is None:
        return min(BELLS,key=lambda k:(dist(position,BELLS[k]),k))
    if current not in BELLS:
        raise ValueError('No such bell')
    return 'A' if current=='B' else 'B'


def heading(position,target):
    dx,dz=(b-a for a,b in zip(position,BELLS[target]))
    if dx==dz==0:
        raise ValueError('Heading is undefined at the bell center')
    return degrees(atan2(dx,dz))


def unit(yaw):
    a=radians(yaw)
    return [sin(a),cos(a)]


def _plus(point,direction,length):
    return [x+y*length for x,y in zip(point,direction)]


def camera(pos,yaw,range_cm):
    """Aim halfway along the camera heading, 95 cm off the ground."""
    front=unit(yaw)
    center=_plus(pos,front,range_cm/2)
    x,z=_plus(center,front,-BACK)
    return dict(yaw=yaw,eyeCm=[x,95+RISE,z],aimCm=[center[0],95,center[1]],focalPx=FOCAL)


def project(rig,point):
    """Top-left pixel coordinates at 1080 square, prior to clipping."""
    x,y,z=(p-o for p,o in zip(point,rig['eyeCm']))
    s,c=unit(rig['yaw'])
    ahead=x*s+z*c
    slope=hypot(BACK,RISE)
    depth=(ahead*BACK-y*RISE)/slope
    if depth<=0:
        raise ValueError('Point behind the camera')
    scale=rig['focalPx']/depth
    return [540+scale*(x*c-z*s),540-scale*(ahead*RISE+y*BACK)/slope]


def bounds(rig,pos,radius,height):
    """Conservative projected rectangle of the full enclosing box, incl. marker."""
    x,z=pos
    pts=[project(rig,(x+dx,y,z+dz)) for dx in (-radius,radius)
         for y in (0,height) for dz in (-radius,radius)]
    return [fn(q[k] for q in pts) for fn in (min,max) for k in (0,1)]


def _margin(box):
    x,y,r,b=box
    return min(x-SAFE[0],y-SAFE[1],SAFE[2]-r,SAFE[3]-b)


def _gap(a,b):
    return max(a[0]-b[2],b[0]-a[2],a[1]-b[3],b[1]-a[3])


def _run(case,t):
    """Movement keys describe the step just completed, not the upcoming step."""
    pos=list(START)
    bell=choose(pos)
    yaw=cam=0
    key='idle'
    focus_range=300
    if case=='select':
        # Right for 10 ticks, face the bell, release, then keep walking right.
        pos[0]+=STEP*(min(t,10)+max(0,t-90))
        if 30<=t<90:
            bell=choose(pos)
            yaw=cam=heading(pos,bell)
            focus_range=dist(pos,BELLS[bell])
        else:
            bell=None
            yaw=90 if t else 0
            if 0<t<=10 or t>90:
                key='right'
    elif case in ('free','orbit'):
        n=min(t,END-t)
        if t:
            key='right' if t<=60 else 'left'
        if case=='free':
            pos[0]+=n*STEP
            yaw=0 if not t else 90 if t<=60 else -90
            bell=None
        else:
            # Angular displacement is arc length divided by radius.
            a=n*STEP/focus_range
            pos=[focus_range*sin(a),-focus_range*cos(a)]
            yaw=cam=heading(pos,bell)
    elif case=='approach':
        n=min(t,20)-min(40,max(t-40,0))+max(0,t-100)
        if 0<t<=20 or t>100:
            key='forward'
        elif 40<t<=80:
            key='back'
        pos=_plus(pos,unit(heading(pos,bell)),n*STEP)
        focus_range=dist(pos,BELLS[bell])
    else:
        if t>=TURN:
            old=bell
            bell=choose(pos,old)
            u=1 if case=='snap' else min(1,(t-TURN)/SPAN)
            yaw=cam=(1-u)*heading(pos,old)+u*heading(pos,bell)
            focus_range=(1-u)*dist(pos,BELLS[old])+u*dist(pos,BELLS[bell])
        n=min(40,max(0,t-TURN-SPAN))
        if TURN+SPAN<t<=TURN+SPAN+40:
            key='forward'
        pos=_plus(pos,unit(yaw),STEP*n)
        focus_range-=STEP*n
    return pos,bell,yaw,cam,key,focus_range


def frame(case,tick):
    if case not in CASES or type(tick)!=int or not 0<=tick<=END:
        raise ValueError('Unknown courtyard run or tick')
    pos,bell,yaw,cam,key,length=_run(case,tick)
    rig=camera(pos,cam,length)
    ranges={k:dist(pos,p) for k,p in BELLS.items()}
    cue=None
    if bell:
        color,shape,pitch=CUES[bell]
        x,z=BELLS[bell]
        cue=dict(color=color,shape=shape,pitch=pitch,atCm=[x,207,z],
                 rangeCm=ranges[bell],inReach=ranges[bell]<=REACH)
    boxes={'player':bounds(rig,pos,25,140)}
    boxes.update({k:bounds(rig,p,36,230) for k,p in BELLS.items()})
    return dict(case=case,tick=tick,key=key,posCm=pos,focus=bell,distancesCm=ranges,
                yaw=yaw,forward=unit(yaw),camera=rig,cue=cue,boxes=boxes,
                marginPx={k:_margin(v) for k,v in boxes.items()},
                clearPx=min(_gap(boxes['player'],boxes[k]) for k in BELLS),
                bellGapPx=_gap(boxes['A'],boxes['B']))


def report():
    def comparison(name):
        f=frame(name,60)
        return dict(xzCm=[round(x,3) for x in f['posCm']],
                    rangeA=round(f['distancesCm']['A'],3),facingDeg=round(f['yaw'],3),
                    bearingA=round(heading(f['posCm'],'A'),3))
    def transition(case):
        fs=[frame(case,t) for t in range(TURN-1,TURN+SPAN+1)]
        angles=[f['camera']['yaw'] for f in fs]
        return dict(yaw=[angles[i] for i in (0,1,16,31)],
                    maxTickDeg=round(max(abs(a-b) for a,b in zip(angles,angles[1:])),6),
                    minMarginPx=round(min(min(f['marginPx'].values()) for f in fs),2))
    def cue(name,t):
        f=frame(name,t)
        return dict(tick=t,focus=f['focus'],cue=f['cue'])
    scans=[frame(c,t) for c in CASES for t in range(END+1)]
    coverage=dict(frames=len(scans),minimumMarginPx=round(min(min(s['marginPx'].values()) for s in scans),2),
                  playerToBellPx=round(min(s['clearPx'] for s in scans),2),
                  bellToBellPx=round(min(s['bellGapPx'] for s in scans),2))
    return dict(fps=FPS,lastTick=END,radiusCm=ARENA,startCm=list(START),
                bells={k:list(p) for k,p in BELLS.items()},reachCm=REACH,
                initialCm=frame('switch',0)['distancesCm'],arcAndLineCm=60*STEP,
                free=comparison('free'),orbit=comparison('orbit'),
                approachCm=[frame('approach',t)['distancesCm']['A'] for t in (0,20,80,120)],
                transitionTicks=[29,30,45,60],snap=transition('snap'),switch=transition('switch'),
                selection=[cue('select',t) for t in (29,30,90)],
                cues=[cue('approach',20),cue('switch',30),cue('switch',100)],
                safeRectPx=list(SAFE),framing=coverage,
                scope='Two stationary bells in an open model court. '
                'Projected bounds test framing only. No game rules, sound or visibility guarantee.')
