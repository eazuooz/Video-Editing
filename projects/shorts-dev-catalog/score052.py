"""Independent tutorial timeline. A movement tick is 1/60 second of the experiment."""
from adapt052 import AIR, CHECKPOINT, FIRST, LEAD, RATE, SPEED, race, remaining, runners

GAME={1,2,3,7,8,17,18,36,46,47}
ENDS=(6,12,16,23,26,31,35,39,42,45)
TICKS={
    4:36,5:60,6:110,
    9:45,10:50,11:75,12:66,
    13:48,14:54,15:66,16:76,
    19:42,20:96,21:105,22:108,23:60,
    24:60,25:48,26:120,
    27:54,28:54,29:60,30:60,31:60,
    32:90,33:90,34:44,35:54,
    37:60,38:60,39:45,
    40:105,41:60,42:171,
    43:66,44:75,45:54,
}
# Clock segments must use all ticks, including takeoff, obstruction and landing.
CLOCK={20,21,26,29,30,31,32,33,38,39,40,42,44}
NARROW=race(0)
RETRY=race(1)
WIDE=race(2)
NEAR=race(2,assistance=False,checkpoint=True)


def view(i):
    if i not in TICKS:
        raise ValueError(i)
    return next(k for k,last in enumerate(ENDS,1) if i<=last)


def span(i):
    view(i)
    return 0,TICKS[i]


def smooth(t,a=0.,b=1.):
    u=min(1.,max(0.,(t-a)/(b-a)))
    return u*u*(3.-2.*u)


def gauge(s,i,t):
    # Physical tiles are counted from the near-left corner up to the far right.
    sides={1:(0,0),2:(0,20),3:(20,22)}
    a,b=sides[s['view']]
    if i in (4,5):
        x=y=2 if i==4 else round(2+98*smooth(t,.05,.89))
    else:
        hit={6:smooth(t,.04,.36)+smooth(t,.55,.91),
             11:smooth(t,.04,.57),12:1+smooth(t,.08,.64),
             15:smooth(t,.06,.68),16:1+smooth(t,.05,.52)}.get(i,0.)
        x,y=(round(remaining(r,hit)) for r in (a,b))
    s.update(left=x,right=y,baseline=a,reduction=b)
    s['zoom']=smooth(t,.50,.92) if i==16 else 0.


def sprint(s,i,tick,t):
    mode={5:'fixed',6:'catch',7:'excess'}[s['view']]
    at={26:tick,29:tick,30:60+tick,31:120+tick,
        32:tick,33:90+tick,34:180,35:180}.get(i,0)
    front,back=runners(at,mode)
    s.update(clock=at,px=back,other=front,progress=front-back,running=i in CLOCK,
             boost=(i==28 and t>=.62) or i==29 or (i==30 and at<120) or i in (32,33),
             item=i==28 and t<.62,
             highlight=i==25 or i==35, size=10.6)
    if i==27:
        s['highlight']=t>.5


def hurdles(s,i,tick,t):
    start=0
    if i==43:
        start=CHECKPOINT*smooth(t,.16,.85)
    if i in (44,45):
        start=CHECKPOINT
    second=FIRST+3
    if i==41:
        second+=2*smooth(t,.10,.87)
    if i==42:
        second=FIRST+5
    count=2
    if i in (19,20):
        count=0
    if i==22:
        count=1+int(.24<=t<.72)
    if i==23:
        count=1
    s.update(start=start,px=start,second=second,count=count,size=12.2,
             progress=second-FIRST if count==2 else 0)
    if i==20:
        s.update(px=tick*SPEED/RATE,clock=tick,running=True)
    if i not in (21,38,39,40,42,44,45):
        return
    run={40:RETRY,42:WIDE,44:NEAR,45:NEAR}.get(i,NARROW)
    at=60+tick if i==39 else 75 if i==45 else tick
    step=run[at]
    phase=-1.
    if step.airborne:
        crossing=FIRST if step.jumped==1 else second
        phase=(at+LEAD-(crossing-start)*RATE/SPEED)/AIR
    s.update(px=step.x,py=step.y,clock=at,phase=phase,ready=step.ready,
             running=not step.blocked,blocked=step.blocked,
             cleared=step.cleared,commands=step.commands,jumped=step.jumped)


def pose(i,tick):
    v=view(i)
    if not 0<=tick<=TICKS[i]:
        raise ValueError((i,tick))
    t=tick/TICKS[i]
    s=dict(id=i,view=v,tick=tick,u=t,px=0.,py=0.,other=0.,clock=0,
           progress=0.,phase=-1.,ready=True,blocked=0,cleared=0,running=False,
           commands=0,jumped=0,left=0,right=0,baseline=0,reduction=0,
           size=12,zoom=0.,count=0,second=7.,start=0.,boost=False,
           item=False,highlight=False)
    if v<=3:
        gauge(s,i,t)
    elif 5<=v<=7:
        sprint(s,i,tick,t)
    else:
        hurdles(s,i,tick,t)
    return {k:round(a,6) if type(a) is float else a for k,a in s.items()}


def testposes():
    for i,d in TICKS.items():
        marks={0,d//2,d}
        if d>=50:
            marks.update([d//4,3*d//4])
        if i in CLOCK:
            marks.update(range(0,d+1,15))
        for j in {21:[48,93],22:[26,78],28:[34],30:[59],33:[29,31],
                  38:[47,48,49],39:[33,36],40:[48,93],42:[48,96,108,123,135],
                  44:[18,63]}.get(i,[]):
            marks.add(j)
        for k in sorted(marks):
            yield pose(i,k)
