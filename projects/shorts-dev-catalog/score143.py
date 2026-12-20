"""Timed toy contact, sample selection, tracing and registration experiments."""
from functools import lru_cache
import trace143 as m

MODEL=m.report()
CUES=tuple((i,i+1,i+2) for i in range(3,54,3))
VIEWS={i:v for v,group in enumerate(CUES,1) for i in group}
# Swap one pose, keep the same six other samples, and use trace143's
# original control interpolation and two-link leg solver without mutation.
SWAP=(0,5,12,30,45,55,60)
SWAPPED=tuple(m._motion(t) for t in SWAP)
KINDS=('source','keys','swap','missed','shifted','aligned','faded','restored')
JOINTS=('hip','chest','head')+tuple(side+joint for side in ('near','far')
    for joint in ('Hip','Knee','Ankle','Heel','Toe','Shoulder','Elbow','Hand'))
UNIT=1000000
# The shared cue phase is not the motion clock. Each span is a separate replay.
SPANS=(
    (0,5,15,21),(14,14,15,16),(0,15,30,45),(0,5,12,12),
    (12,13,14,15),(15,24,30,45),(15,24,30,45),(45,45,45,55),
    (0,12,15,15),(15,15,15,15),(15,15,15,15),(30,30,30,30),
    (0,15,30,45),(0,0,5,15),(5,5,10,15),(12,15,15,16),(12,15,16,45))
SWITCH=(14,25,29,31,33,34,35,37,38,45,49)
KEYS=tuple((i,60) for i in VIEWS if i not in (6,10,12,18,24,27,36,39,42,46,51))+(
    (14,23),(35,0),(38,30),(49,23))


def clock(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Expected a demonstration line and an integer cue phase')
    a,b=SPANS[i//3-1][i%3:i%3+2]
    return a+((b-a)*max(0,min(46,tick-7))+23)//46


@lru_cache(None)
def rig(kind,t):
    if kind=='swap':
        return m._rig(m._mix(SWAP,SWAPPED,t))
    return m._rig(m._pose(kind,t))


def joints(kind,t):
    pts=rig(kind,t)
    return [round(val*UNIT) for k in JOINTS for val in pts[k]]


def sample_times(kind):
    return SWAP if kind=='swap' else m.TIMES.get(kind,())


def pose(i,tick):
    t=clock(i,tick)
    v=VIEWS[i]
    def after(line,at=24):
        return i>line or i==line and tick>=at
    paired=4<=v<=8
    a=('swap' if (v in (4,5,6) and after(14)) or v==16 and not after(49) else
       'keys' if v in (4,16) else 'missed' if v in (7,8) else 'source')
    b=('keys' if paired else
       'faded' if v in (9,10) and after(29) or v==11 and not after(33)
                    or v==12 and after(37) and not after(38) else
       'restored' if v in (11,13,17) or v==12 and after(38) else
       'shifted' if v==14 or v==15 and not after(45) else
       'aligned' if v==15 else 'source')
    # 0 single wide, 1 close, 2 paired takeoff, 3 paired wide, 4 paired landing,
    # 5 synchronized toy and silhouette, 6 pixel feet, 7 whole tracing sheet.
    view=(0 if v in (1,3) else 1 if v in (2,16) else 2 if v in (4,5)
          else 3 if v in (6,7) else 4 if v==8 else 5 if v in (9,13,17)
          else 7 if v==12 or i==35 else 6)
    pin=list(m.PIN)
    if b in ('shifted','aligned'):
        pin=m.frame(b,t)['measuredPin']
    return dict(id=i,tick=tick,view=v,clock=t,lens=view,
                a=KINDS.index(a),b=KINDS.index(b),upper=joints(a,t),lower=joints(b,t),
                marksA=list(sample_times(a)) if paired else [],
                marksB=list(m.KEYS) if paired else [],pin=pin,
                highlight=int(after(14) and v in (4,5) or v==7),
                measure=int(v in (2,5,16) or v==8 and after(25)),
                faint=int(b=='faded' and not (v==10 and after(31) or v==11 or v==12)),
                refill=int(b=='restored' and (v==11 and not after(34) or v==12 and tick<46)),
                showSpeck=int(i==35 and not after(35)),align=int(v in (14,15)),
                ruler=int(v==6 and i==19 or v==7 and i in (21,22)))


def poses():
    items=[]
    extra={4:(14,),5:(16,),10:(24,),11:(42,),18:(16,),20:(44,),23:(42,44),
           26:(46,54),38:(),39:(5,12),40:(16,),41:(44,),44:(10,),53:(24,30,44)}
    for i in VIEWS:
        ticks={0,30,60}
        if i in SWITCH:
            ticks.update((23,24))
        if i==38:
            ticks.update((45,46))
        for wanted in extra.get(i,()):
            if not any(clock(i,t)==wanted for t in ticks):
                ticks.add(next(t for t in range(61) if clock(i,t)==wanted))
        items.extend(pose(i,t) for t in sorted(ticks))
    return items
