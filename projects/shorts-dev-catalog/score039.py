"""A clock for the bell experiment. Times are milliseconds on a common server timeline.

A moving gold bell and its archived position are deliberately separate. The tagger
stands still. The bell covers four millimetres in one simulated millisecond.
"""
from tag039 import test_view as decision

GAME={1,2,6,27,34}

def scene(i):
    if not 1<=i<=35:raise ValueError(i)
    if i in GAME:return 0
    return 1+sum(i>k for k in (8,15,20,26))

def path(t,turn):
    """Bell centre in millimetres. Wrap the path round a corner only in the last view."""
    mm=t*4
    return (500,mm-500) if turn and mm>500 else (mm,0)

def behind_wall(t):
    # The lane turns at x=500. A wall ends at x=330 and starts at z=120.
    # A line from the origin touches the wall when x=330 already reaches z=120.
    x,z=path(t,True)
    return x==500 and z*330>=120*x

def pose(i,tick):
    view=scene(i)
    if not view or not isinstance(tick,int) or not 0<=tick<=100:raise ValueError((i,tick))
    def sweep(a,z):return a+round((z-a)*tick/100)
    # The first shot is a question, not a prediction about any particular server.
    origin=100 if i in (32,33) else 0
    press=origin+100
    arrival=press+50
    reply=arrival+50
    tx,rx=50,100
    now=press
    if view==1:
        tx=rx=0
        now={3:sweep(-100,150),4:150,5:sweep(150,-120),7:sweep(-120,-55),8:sweep(-55,0)}[i]
    elif i in (9,10,11,12):
        tx=rx=0
        now={9:-150,10:sweep(-150,150),11:150,12:150}[i]
    elif i==13:
        tx=sweep(0,50)
        rx=sweep(0,100)
        now=150-tx
    elif i in (18,22):now=sweep(press,arrival)
    elif i in (19,20,21,23,24,25,33):now=arrival
    elif i==26:now=sweep(arrival,arrival+130)
    elif i==28:now=sweep(-120,press)
    elif i==29:now=sweep(press,reply)
    elif i in (30,31):now=reply
    elif i==32:now=sweep(100,arrival)
    elif i==35:now=press
    # Preserve precisely the caller's image once the button is pressed.
    pending=i>=16 and now>=press
    visible=origin if pending else now-rx
    runner=now+tx
    verdict=decision(origin_ms=origin)
    # Labels are latched only after reception. The runner's return path takes another 50 ms.
    show=(i==20 or 24<=i<=26 or i in (29,30,31,33)) and now>=(reply if i in (29,30,31) else arrival)
    found=verdict['atArrival'] if i==20 else verdict['fromHistory']
    return dict(id=i,view=view,tick=tick,runnerMs=runner,serverMs=now,taggerMs=visible,
                historyMs=origin,pressMs=press,arrivalMs=arrival,replyMs=reply,
                useRecord=int(i in (23,24,25,26,33)),pressed=int(pending),
                result=int(found) if show else -1,occluded=int(view==5 and behind_wall(runner)))

def testposes():
    for i in range(1,36):
        if not scene(i):continue
        ticks=(0,50,100)
        if i==29:ticks=(0,19,20,21,50,99,100)
        if i==32:ticks=(0,49,50,66,67,99,100)
        for t in ticks:yield pose(i,t)
