"""Common 60 Hz photo experiment. Each display selects its own position record."""
from math import floor
from corner087 import Photo, runner

SCENES=[[2,3],[4,5],[6,8],[9,10],[12,13],[14,15],[16,17],[18,20],[21,23],[24,25],[26,27],[28,29],[30,31],[32,32],[34,35],[36,37],[38,39],[40,42],[43,44],[45,45],[47,48],[49,50],[51,52],[53,55],[57,58],[59,60],[61,62],[63,64],[65,66],[67,69],[70,71],[72,73],[74,75],[76,77],[79,81],[82,83],[84,85]]
VIEWS={i:j for j,(a,b) in enumerate(SCENES,1) for i in range(a,b+1)}
ENDS={b for a,b in SCENES}
# Clock changes at whole ticks. A stopped clock holds the exact pose under discussion.
TRANSITIONS={
    2:(-4,0),3:(0,3),4:(-6,-2),5:(-2,-2),6:(-2,-2),7:(-2,0),8:(0,0),
    12:(-4,-2),13:(-2,-1),14:(-1,-1),15:(-1,3),16:(-3,-1),17:(-1,1),
    18:(-3,-1),19:(-1,0),20:(0,1),21:(-2,0),24:(0,1),25:(1,2),
    26:(2,3),27:(3,5),28:(5,5),29:(5,6),30:(0,6),31:(6,6),32:(6,6),
    34:(2,5),35:(5,8),36:(0,0),37:(0,0),38:(0,2),39:(2,3),40:(3,4),
    41:(0,3),42:(3,9),43:(-3,0),44:(0,3),45:(3,6),47:(0,6),48:(6,11),
    49:(11,12),50:(12,12),51:(12,13),52:(13,15),53:(15,16),54:(16,16),55:(16,16),
    57:(16,17),58:(17,19),84:(0,6),85:(6,16)}
TICKS={i:(60 if i in (15,30,35,42,45,47,48,66,74,84,85) else 36) for i in VIEWS}
DEFAULT=Photo()
SHORT=Photo(incoming=1,back=1)
LONG=Photo(incoming=6,back=6)
MAP_SCALE=74


def focal(view,progress):
    # Keep both cameras matched. Move closer to inspect a lens, then pull back.
    # The shutter and all server comparisons use the same fixed focal length.
    if view in (1,2,3,4):
        return 476+149*min(1.,(view-1+progress)/2.8)
    if view in (5,6):
        return 620-92*(view-5+progress)/2
    if view in (7,8,9):
        return 528+97*(view-7+progress)/3
    if 13<=view<=18:
        return 625-106*(view-13+progress)/6
    if 19<=view<=22:
        return 519+106*(view-19+progress)/4
    return 625

def between(a,b,u):
    return a+floor((b-a)*u+.5)


def pose(i,tick):
    v=VIEWS[i]
    if type(tick) is not int or not 0<=tick<=TICKS[i]:
        raise ValueError('Invalid capture tick')
    u=tick/TICKS[i]
    phase=min(1,max(0,(u-.06)/.78))
    p=SHORT if v in (17,35) or i==40 else LONG if i in (41,42) else DEFAULT
    server=26<=v<=36
    photo=p.photo(14 if v==35 else 16, 5 if 32<=v<=35 else 7)
    if server:
        now=photo['arrival']
        start,end={
            65:(19,12),66:(12,12),72:(12,12),73:(12,14),74:(19,14),82:(14,12)
        }.get(i,(now,now) if i<65 else (12,12) if i<=71 or i in (79,80,81,83) else (14,14))
        read=between(start,end,phase)
        a,b=read-p.outgoing,photo['image']
    else:
        now=between(*TRANSITIONS.get(i,(0,0)),phase)
        read=now
        a,b=now,now if v in (5,6) else min(now,16)-p.delay
    xa,xb=runner(a)[0],runner(b)[0]
    # Both fixed focal lengths cover 6 units to the opposing camera. Wall spans x<=0.
    return dict(id=i,tick=tick,view=v,step=now,server=server,record=read,delay=p.delay,
        a=a,b=b,xa=xa,xb=xb,focal=focal(v,(i-SCENES[v-1][0]+u)/(SCENES[v-1][1]-SCENES[v-1][0]+1)),visibleA=xa>0,visibleB=xb>0,progress=u,
        marks=[0 if not server else xa,1.18,-3 if not server else 3,xb,1.18,3,xa,1.18,3,0,1.18,-3],
        frozen=(53<=i<=83 and now>=photo['button']),limit=photo['limit'],age=photo['age'],
        arrival=photo['arrival'],shutter=photo['button'])


def projections(s):
    # Two camera screens followed by the two lens centres as seen from overhead.
    yield 270+s['focal']*s['xa']/6,316.
    yield 810+s['focal']*s['xb']/6,316.
    yield 540-MAP_SCALE*3,794-MAP_SCALE*s['xa']
    yield 540+MAP_SCALE*3,794.


def testposes():
    for i,last in TICKS.items():
        for t in sorted({0,last//4,last//2,3*last//4,last}):
            yield pose(i,t)
