"""A single 60 Hz scene clock. Top and bottom panels share the same instant."""
from math import cos, sin, radians, degrees, dist, floor, pi
import walk088 as walk
from swing088 import clearance, WIDTH

SCENES=[[2,3],[4,5],[6,7],[8,9],[10,11],[12,12],[13,14],[15,16],[17,18],[19,20],[21,22],[24,25],[26,26],[27,27],[28,29],[30,30],[32,33],[34,35],[36,37],[38,39],[40,41],[43,44],[45,45],[46,46],[47,48],[49,50],[51,51],[52,53],[54,54],[55,55],[56,57],[58,59],[60,60],[61,62],[63,64],[66,66],[67,68],[69,70],[71,72],[73,74],[75,75],[76,77],[79,80],[81,82]]
VIEWS={i:j for j,(a,b) in enumerate(SCENES,1) for i in range(a,b+1)}
ENDS={b for a,b in SCENES}
# One step number at each line boundary.
ROUTES=[
 ('miss',78,90,108),('stop',0,27,54),('far',0,54,78),('far',78,78,78),
 ('close',0,54,78),('close',78,78),('stop',22,54,78),
 ('miss',78,99,104),('miss',86,96,116),('miss',92,97,109),('fixed',77,113,180),
 ('far',54,78,78),('stop',0,54),('fixed',0,0),('fixed',0,5,53),('fixed',53,77),
 ('fixed',39,64,94),('fixed',94,111,180),('fixed',61,77,81),('fixed',81,112,152),
 ('fixed',77,98,180),('legs',0,33,66),('moving',39,66),
 ('moving',39,66),('moving',56,66,70),('moving',58,66,74),('moving',66,79),
 ('moving',66,73,79),('moving',79,109),('button',0,26),('button',26,43,117),
 ('wrong',0,26,41),('wrong',41,50),('reverse',0,26,120),('button',17,27,60),
 ('push',0,22),('push',22,71,145),('push',0,19,22),('push',22,32,42),
 ('push',48,70,120),('damped',0,95),('push',0,55,120),
 ('fixed',43,77,94),('button',0,56,160)]
PAIRED={28:'slow',42:'damped'}
HAND={1,3,4,5,7,8,9,10,12,16,17,23,24,25,26,27,28,29,43}
FEET={2,13,14,15,22}
RANGES={i:row[1+i-a:3+i-a] for (a,b),row in zip(SCENES,ROUTES,strict=True)
        for i in range(a,b+1)}
TICKS={i:max(24,b-a) for i,(a,b) in RANGES.items()}


def controller(view,step):
    """A held reverse input during a non-interruptible open action."""
    stick=-1 if view in (19,20,21) and step>=77 else 0
    locked=step<180 and view in (19,20,21)
    return stick,0 if locked else stick


def camera(p,close):
    x,z=.76,p['side']*p['z']
    if close=='hand':
        mid=(z+p['grip'][2])/2
        return [13,-66,max(1.95,1.12+abs(z-p['grip'][2])),1.01,1.025,mid]
    if close=='foot':
        return [26,-55,2.95,x,.23,z*.5-.22]
    if close=='map':
        return [90,-90,4.25,.58,0.,z*.25+.08]
    return [13,-56 if p['side']==1 else -124,5.55,.68,1.0,z*.39+.09]


def project(cam,pos,panel):
    pitch,yaw,span,*focus=cam
    a,b=radians(pitch),radians(yaw)
    x,y,z=(v-f for v,f in zip(pos,focus,strict=True))
    h=cos(b)*x-sin(b)*z
    v=cos(a)*y+sin(a)*(sin(b)*x+cos(b)*z)
    return 540+h*1080/span,270+540*panel-v*1080/span


def scene(mode,step):
    p=walk.pose(mode,step)
    p['leftZ']=p['z']+.16*cos((p['z']-walk.STOP)*pi/walk.STEP)+.075
    if mode in ('push','damped'):
        q=walk.physics(1.15 if mode=='push' else 3.)[step]
        p.update(impulse=q.impulse,omega=q.omega,arm=q.arm)
    return p


def pose(i,tick):
    v=VIEWS[i]
    if type(tick) is not int or not 0<=tick<=TICKS[i]:
        raise ValueError('Invalid capture tick')
    u=tick/TICKS[i]
    a,b=RANGES[i]
    t=a+floor((b-a)*u+.5)
    p=scene(ROUTES[v-1][0],t)
    close='hand' if v in HAND else 'foot' if v in FEET else 'map'
    main='hand' if v==28 else 'map' if v==42 else 'wide'
    second=scene(PAIRED[v],t) if v in PAIRED else p
    stick,effective=controller(v,t)
    return dict(id=i,tick=tick,view=v,step=t,progress=u,actor=p,second=second,
                paired=v in PAIRED,above=camera(p,main),below=camera(second,close),
                main=main,close=close,stick=stick,applied=effective,
                opposite=clearance(.76,.35,p['angle']) if v==35 else None)


def testposes():
    for i,last in TICKS.items():
        for t in sorted({0,last//4,last//2,3*last//4,last}):
            yield pose(i,t)
