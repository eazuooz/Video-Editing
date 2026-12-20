"""Episode 117. The 60 Hz presentation clock and independent exposure oracle."""
from functools import lru_cache
from math import cos, sin, radians
import shutter117 as model

CUES = ((4,5),(6,9),(10,13),(14,18),(19,22),(23,28),(32,34),(35,37),(38,40),
        (41,46),(47,50),(51,54),(55,59),(60,62),(63,65),(66,69))
VIEWS = {i:v for v,(lo,hi) in enumerate(CUES,1) for i in range(lo,hi+1)}
ROAD = (7,8,9,10,16)
EXTRA = {4:(0,1,2,32),6:(0,15,45,60),10:(0,60),16:(0,60),21:(0,60),
         23:(0,1,2,3,29,31,32,59,60),28:(60,),32:(0,60),33:(0,60),
         34:(0,60),35:(0,1,2,3,60),37:(0,60),39:(0,60),41:(0,60),
         43:(0,60),47:(0,1,2,3,29,31,60),51:(0,1,2,3,60),56:(0,15,45,60),
         57:(0,60),61:(0,60),64:(0,60),66:(0,1,2,60),69:(0,60)}
KEYS = ((4,30),(6,15),(9,30),(11,30),(13,30),(15,30),(16,60),(17,30),
        (22,30),(23,0),(23,1),(23,2),(34,0),(34,30),(34,60),(35,30),
        (37,60),(40,30),(43,30),(46,30),(47,1),(47,2),(51,1),(51,2),
        (56,45),(58,30),(61,30),(65,30),(66,30),(67,30),(68,30),(69,30))


def lane(fps,shutter,frame,turns=1):
    return dict(fps=fps,shutter=shutter,frame=frame,turns=turns)


def pose(i,tick):
    if type(i) is not int or i not in VIEWS or type(tick) is not int or not 0<=tick<=60:
        raise ValueError('Expected a shutter cue and presentation tick in 0..60')
    v = VIEWS[i]
    clock = 60*(i-CUES[v-1][0])+tick
    k = clock//2
    phase = 0.
    if v in (1,6):
        lanes = [lane(30,0,k),lane(30,180,k)]
    elif v==2:
        # 24 Hz examples are stepped photographs, never a 24-to-60 cadence.
        photo = 6*(tick//15) if i==6 else (i-7)
        lanes = [lane(24,0,photo),lane(24,180,photo)]
    elif v==3:
        a = int(i!=10 or tick>=30)
        lanes = [lane(24,180,a),lane(24,180,a+1)]
    elif v==4:
        phase = 0. if i<16 else (.5*tick/60 if i==16 else 1.)
        lanes = [lane(24,0,1),lane(24,180,1)]
    elif v==5:
        a = int(i==22 or i==21 and tick>=30)
        lanes = [lane(30,0,a),lane(30,0,a+1)]
    elif v in ROAD:
        # Parked camera gets one bounded drive-by, with ten input frames
        # on each side of the centre. Tracking and its counterexample share time.
        a = (0 if i<34 else min(20,tick//2)) if v==7 else k
        lanes = [lane(30,h,a) for h in ((0,90,180) if v==16 else (180,))]
    elif v==11:
        lanes = [lane(30,0,k),lane(60,0,clock)]
    elif v==12:
        lanes = [lane(60,0,clock),lane(60,0,clock,2)]
    elif v==13:
        phase = (tick/60 if i==56 else 0. if i==55 else 1.)
        lanes = [lane(30,0,0),lane(30,180,0)]
    else:
        # Compare stills at a common physical centre time, not adjacent clocks.
        lanes = [lane(30,90 if v==15 else 180,2),lane(60,180,4)]
    return dict(id=i,tick=tick,view=v,clock=clock,phase=phase,road=v in ROAD,
                following=v in (8,9,10,16),uniform=v==9,lanes=lanes)


def pilot():
    for i in VIEWS:
        for t in sorted({30,*EXTRA.get(i,())}):
            yield pose(i,t)


@lru_cache(None)
def rotor(fps,shutter,frame,turns):
    return model.rotor(frame,fps,shutter,turns)


def marker(l,offset=0.,zoom=False):
    angle = radians(offset+(0 if zoom else rotor(**l)['center']))
    mag = 8 if zoom else 1
    return [270+160*mag*sin(angle),270+160*mag*(int(zoom)-cos(angle))]


def photo(l):
    q = rotor(**l)
    return dict(count=len(q['samples']),angles=list(q['samples']),seconds=q['seconds'],
                center=q['center'],step=q['step'],sweep=q['sweep'],arc=q['tipArc'],
                edgeXY=marker(l,-q['sweep']/2)+marker(l,q['sweep']/2),
                tipXY=marker(l),nextXY=marker(l,q['step']),
                zoomEdges=marker(l,-q['sweep']/2,True)+marker(l,q['sweep']/2,True))


def road(row,l):
    fps,h,f = l['fps'],l['shutter'],l['frame']
    cam = 12 if row['following'] else 0
    p = model.pan(fps,h,camera=cam)
    speed = p['uniformCar'] if row['uniform'] else p['car']
    seconds = float(model.exposure(fps,h))
    n = 33 if h else 1
    car = 540+(f-10)*(12-cam)*80/fps
    post = 540+((64-f*cam*80/fps+144)%288)-144
    offsets = [(i+.5)/n-.5 for i in range(n)]
    wheel = 12*80/40 * (f-10)/fps
    return dict(count=n,seconds=seconds,star=car,post=post,carTravel=p['car'],
                postTravel=p['post'],filterTravel=speed,wheel=wheel,
                wheelAngles=[wheel+(0 if row['uniform'] else q*seconds*24) for q in offsets],
                starXs=[car+q*speed for q in offsets],postXs=[post+q*p['post'] for q in offsets])


def validate(row):
    if row!=pose(row['id'],row['tick']):
        raise ValueError('Unexpected exposure clock or angle')
    return [road(row,l) if row['road'] else photo(l) for l in row['lanes']]
