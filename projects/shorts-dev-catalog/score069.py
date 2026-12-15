"""One catching drill. Compare window, hand, and arrival on the same 60 Hz clock."""
from math import sin,pi
from catch069 import Flight,sample,hands,PRESS,READY,LINE,Y,RADIUS,ease,allowed
from functools import lru_cache

SCENES=[(3,6),(9,14),(15,18),(21,25),(26,29),(32,34),(35,38),
        (39,43),(46,49),(50,53),(54,57),(60,63),(64,67)]
VIEWS={i:n for n,(a,b) in enumerate(SCENES,1) for i in range(a,b+1)}
ENDS={b for a,b in SCENES}

# Subtitle numbers map to the start and end of a slowed-down section.
# The generated film has exactly one output frame per timeline sample.
STEPS={
 3:(0,10),4:(10,15),5:(15,16),6:(16,16),
 9:(0,3),10:(3,6),11:(6,9),12:(9,10),13:(10,14),14:(14,16),
 15:(16,16),16:(16,16),17:(16,16),18:(16,20),
 21:(0,6),22:(6,10),23:(10,16),24:(16,20),25:(20,23),
 26:(5,10),27:(10,13),28:(13,17),29:(13,18),
 32:(3,9),33:(9,13),34:(8,12),
 35:(3,9),36:(9,15),37:(15,16),38:(9,16),
 39:(5,10),40:(10,10),41:(10,10),42:(10,10),43:(10,16),
 46:(10,16),47:(16,16),48:(5,10),49:(10,10),
 50:(10,10),51:(10,11),52:(11,15),53:(15,16),
 54:(10,10),55:(10,12),56:(12,16),57:(16,22),
 60:(6,10),61:(10,13),62:(13,16),63:(16,16),
 64:(16,16),65:(6,10),66:(10,15),67:(15,22)}
assert STEPS.keys()==VIEWS.keys()
TICKS={i:(60 if a!=b or i in (6,17,47,49,64) else 30) for i,(a,b) in STEPS.items()}

def drill(i,u):
    view=VIEWS[i]
    if view==4: mode='wait'
    elif i in (32,33):mode='snap'
    elif view==7:mode='mid'
    elif view in (1,2,3,12) or i==64:mode='panel'
    else:mode='blend'
    arrival=17 if 26<=i<=28 else 18 if i==29 else 16
    lane=0 if i in (38,46) else min(2,int(3*u)) if i==47 else 2
    return Flight(arrival,lane),mode

def lens(i,u):
    # Side-on for reading the ruler. Move closer only for a frozen pose.
    v=VIEWS[i]
    full=(.49,1.02,3.15,6.,-15.)
    close=(.36,1.32,1.79,2.,-9.)
    detail=(.23,1.36,1.23,2.,-21.)
    rule=(.41,1.34,1.69,0.,0.)
    def between(a,b):return tuple(p+(q-p)*ease(u) for p,q in zip(a,b))
    if i==6 or i==17 or i==64:return between(close,detail)
    if i==18:return detail
    if v in (1,2,4,12):return full
    if v==7:return (.55,1.31,2.04,0.,0.)
    if v==8:return (.51,1.31,1.78,0.,0.)
    if v==10:return rule
    if v==5:return (.51,1.30,1.94,2.,-9.)
    if i in (15,16,47,49,54,55,56,57,66,67):return close
    return full

@lru_cache(None)
def pose(i,tick):
    assert i in STEPS and 0<=tick<=TICKS[i]
    u=tick/TICKS[i]
    begin,end=STEPS[i]
    t=begin+(end-begin)*u
    flight,mode=drill(i,u)
    now=round(t,6)
    clock=int(now)
    s=sample(clock,flight,mode)
    # Interpolate geometry between simulation ticks, never the success test.
    x,y,w,opened,caught=hands(now,flight,mode)
    bx,by,*_=flight.state(now)
    if s['linked']:bx,by=x+RADIUS,y+.043
    # Unlinked balls leave at the crossing plane, keeping the path out of the player's body.
    visible=now<=flight.arrival or s['linked']
    focusX,focusY,size,pitch,yaw=lens(i,u)
    action=ease((now-PRESS)/6)
    reach=sin(pi*action)
    settle=ease((now-flight.arrival)/6) if s['linked'] else 0.
    return dict(id=i,tick=tick,view=VIEWS[i],progress=u,clock=clock,seconds=now/60,
      mode=mode,arrival=flight.arrival,lane=flight.lane,status=s['status'],
      opening=opened,closing=s['closing'],live=s['live'],linked=s['linked'],visible=visible,
      ball=[bx,by],wrist=[x,y],weight=w,height=Y[flight.lane],guess=s['pose'],
      hip=[-.07+.023*action-.036*settle,.788+.016*reach-.012*settle],
      lean=.067+.043*reach-.015*settle,
      center=[focusX,focusY-.094*size],size=size,pitch=pitch,yaw=yaw)

def testposes():
    for i,steps in TICKS.items():
        ticks=set(range(0,steps+1,10))|{steps//2}
        if i in (4,18,23,28,29,33,37,38,47,51,52,56,67):
            ticks.update(range(0,steps+1,3))
        for t in sorted(ticks):yield pose(i,t)
