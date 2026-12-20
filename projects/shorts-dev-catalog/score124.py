"""Model clock, camera geometry and independent sensor expectations for the 124 bench."""
from functools import lru_cache
from math import cos, radians, sin

import sweep124 as model


CUES=((4,5),(6,8),(9,11),(12,13),(14,16),(17,19),(20,24),(25,27),(30,32),
      (33,35),(36,39),(40,41),(42,44),(45,48),(49,53),(54,56),(57,60))
VIEWS={i:v for v,(lo,hi) in enumerate(CUES,1) for i in range(lo,hi+1)}
# Pairs are model instants, not narration duration. Each fast replay is explicitly slowed.
CLOCK={4:(8,14),5:(14,14),6:(4,9),7:(9,9),8:(9,15),
       9:(0,0),10:(0,0),11:(0,10),12:(10,11),13:(11,19),
       14:(10,15),15:(15,17),16:(17,19),17:(11,11),18:(11,12),19:(12,18),
       20:(10,19),21:(12,17),22:(17,17),23:(17,17),24:(10,19),
       25:(10,10),26:(16,19),27:(19,24),30:(14,14),31:(14,15),32:(14,15),
       33:(14,14),34:(15,15),35:(15,15),36:(14,14.25),37:(14.25,14.75),
       38:(14,15),39:(14.5,14.5),40:(14,15),41:(14,15),
       42:(14,15),43:(15,15),44:(15,15),45:(14,14),46:(14,14.5),
       47:(14.5,15),48:(15,15),49:(14,14),50:(14,15),51:(15,15),
       52:(15,15),53:(15,15),54:(12,17),55:(17,19),56:(19,24),
       57:(14,14),58:(14,14),59:(14,14.5),60:(14.5,15)}
# The two circuits and the decision lamp have different meanings.
OFF,BYPASS,WINDOW,SAMPLE,LINE,DISK,CLIPPED=range(7)
LAMP_X=898
LAMP_Y=(151,240,329)
AZIMUTH,ELEVATION=-10,31
KEYS=((5,60),(8,60),(10,60),(12,60),(13,53),(16,30),(18,60),(19,60),(20,30),
      (21,60),(24,60),(26,50),(33,60),(34,60),(36,60),(37,30),(37,60),(39,60),
      (41,30),(44,60),(46,60),(48,60),(50,33),(51,60),(52,60),(55,30),(56,60),
      (58,60),(59,60),(60,60))


def mode(view):
    if view<5:
        return OFF
    if view==5:
        return BYPASS
    if view<=8:
        return WINDOW
    if view<=12:
        return SAMPLE
    if view==13:
        return LINE
    return CLIPPED if view==16 else DISK


def pose(i,tick,last=60):
    if (type(i) is not int or i not in CLOCK or type(tick) is not int or type(last) is not int
            or not 0<=tick<=last or last<1):
        raise ValueError('Expected a 124 demo cue and valid tick')
    v=VIEWS[i]
    a,b=CLOCK[i]
    u=tick/last
    trial=-1
    x=0.
    speed=model.FAST if 31<=i<=53 or v==17 else model.NORMAL
    if v==8:
        x=8*u if i==25 else 8.
    elif i==30:
        x=8*(1-u)
    elif v==16:
        x=8.
    elif v==15:
        trial=0 if i==49 else min(9,tick*10//(last+1)) if i==50 else 9
        x=-8+1.6*trial
        if i==50:
            # Each illustrated pass must contain both of its integer photos.
            first=(trial*(last+1)+9)//10
            final=((trial+1)*(last+1)+9)//10-1
            u=(tick-first)/max(1,final-first)
    t=a+(b-a)*u
    if i in (11,12,13,18,19,20,21):
        t=round(t)
    # Exactly represent hundredths and halves in an integer packet.
    return dict(id=i,view=v,tick=tick,last=last,timeMilli=round(t*1000),xMilli=round(x*1000),
                speed=int(speed),trial=trial,mode=mode(v))


def pilot():
    for i,(a,b) in CLOCK.items():
        times={60}
        if a!=b or i in (25,30):
            times.update((0,30))
        if i in (25,31,32,37,38,40,41,42,46,47,55,59,60):
            times.update((15,45))
        if i in (11,12,13,19,20,21,24):
            times.update(round(60*k/(b-a)) for k in range(int(b-a)+1))
        if i in (26,55):
            times.update((20,29,31,40,50))
        if i in (38,41):
            times.update((1,14,16,44,46,59))
        if i==50:
            times.update(range(61))
        times.update(t for cue,t in KEYS if cue==i)
        # Use the last equivalent picture on held cues, preserving frame order.
        ticks={}
        for tick in sorted(times):
            s=pose(i,tick)
            ticks[(s['timeMilli'],s['xMilli'],s['trial'])]=s
        yield from sorted(ticks.values(),key=lambda r:r['tick'])


def oblique(x,y,z):
    yaw,elevation=radians(AZIMUTH),radians(ELEVATION)
    return (414+13.2*(cos(yaw)*x+sin(yaw)*y),
            217-13.2*((-sin(yaw)*x+cos(yaw)*y)*sin(elevation)+z*cos(elevation)))


def lens(s,j=0):
    if s['view']==16:
        return 270+540*j,582,13.5
    return 540,588,34 if s['speed']==16 else 26


def project(s,j,x,y):
    cx,cy,k=lens(s,j)
    return cx+k*x,cy-k*y


@lru_cache(maxsize=80)
def run(speed,xm):
    return model.measure((xm/1000,3.),speed)


def bits(ticks):
    return sum(1<<n for n in ticks)


def limits(span):
    if span is None:
        return [-1.,-1.,0.]
    return [span['enter'],span['leave'],int(span['leaveIncluded'])]


def expected(s):
    time=s['timeMilli']/1000
    speed,xm=s['speed'],s['xMilli']
    target=(xm/1000,3.)
    p=model.pose(time,target,speed)
    r=run(speed,xm)
    gate=s['view']>=6 and p['active']
    path=r['contact']
    # The lamp for a sweep latches only after an eligible centre has been reached.
    hits=[False,p['overlap'],p['eligible'],time in r['sampledTicks'],
          r['thin'] is not None and time>=r['thin']['enter'],
          path is not None and time>=path['enter'],path is not None and time>=path['enter']]
    return dict(lamps=[p['overlap'],gate,hits[s['mode']]],
                masks=[bits(r[k]) for k in ('visibleTicks','sampledTicks','sweptTicks')],
                contact=limits(path),visible=limits(r['visible']),thin=limits(r['thin']),
                metrics=[*p['centre'],*target,p['distance'],p['clearance']],
                angles=[AZIMUTH,ELEVATION],passCount=int(path is not None and time>=path['enter']))
