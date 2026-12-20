"""121 clocks and independent measurements for a finite reward table. No random draws."""
from functools import lru_cache
from hashlib import sha256
from math import cos, pi, sin
import tickets121 as tickets


CUES=((4,6),(7,11),(12,14),(15,17),(18,21),(22,25),(28,30),
      (31,34),(35,36),(37,39),(40,43),(44,46),(47,50),(51,53),
      (54,58),(59,64),(65,67))
VIEWS={i:j for j,(lo,hi) in enumerate(CUES,1) for i in range(lo,hi+1)}
# The glass is deliberately independent of the prize indicated by the socket.
GLASS=('f5ba3f','ef609a','78d052','ae83ff','fd8939','f65249','50dcd0','e8da55')
PRIZES=('f89c45','60dfb0','469cff')
GROUPS=('fbab53','62d9ae','a78df5','f77a8c','5aa4f9')
KEYS=((5,60),(6,60),(9,60),(10,60),(14,60),(15,60),(16,60),(18,60),(20,30),(21,60),
      (23,60),(24,60),(30,60),(34,60),(36,60),(39,60),(41,60),(42,60),(43,60),(44,60),
      (45,60),(49,60),(50,60),(51,60),(53,60),(56,60),(57,15),(57,45),(58,60),
      (60,60),(61,30),(62,60),(63,60),(64,60),(66,60),(67,60))
GRID_X,GRID_Y,STEP=46,198,6
PORT=(153.,306.)
EXIT=(187.,388.)
TICKETS=(29999,30000,32767)
HIDDEN,READY,SEATED,LOADING,MOVING,RETURNING,INSIDE=range(7)


def pose(i,tick,last=60):
    """Only integer cue times are inputs. A whole marble is counted after seating."""
    if (type(i) is not int or i not in VIEWS or type(tick) is not int or type(last) is not int
            or last<1 or not 0<=tick<=last):
        raise ValueError('Expected a demonstration line and in-range tick')
    t=tick/last
    v=VIEWS[i]
    small=v<=7 or v in (15,17)
    large=8<=v<=14 or v>=16
    taken=seated=back=0.
    if small:
        if i==6:
            seated=taken=8.
        elif i==9:
            taken=8*t
        elif i>=10:
            taken=8.
            if i>=54 or v>=5:
                seated=6. if i<=19 else 6+2*t if i==20 else 8.
            elif i>=14:
                seated=3*t if i==14 else 3+t if i==15 else 4+2*t if i==16 else 6.
        if i==57:
            back=2*t
        elif i>=58:
            back=2.
    # First show empty slots, then fill one complete level at a time.
    used=0
    if large and i>=41:
        if i==41:
            used=10000*tick//last
        elif i==42:
            used=10000+20000*tick//last
        elif i==43:
            used=30000
        elif i==44:
            used=30000+2768*tick//last
        else:
            used=32768
    corrected=i>61 or (i==61 and 2*tick>=last)
    return dict(id=i,view=v,tick=tick,last=last,small=small,large=large,
                taken=taken,seated=seated,back=back,used=used,corrected=corrected,
                focus=0 if v==13 else 4 if v==14 else -1,
                lift=t if i in (47,51) else float(v in (13,14)),
                branch=t if i==61 else float(i>61),
                colours=[int(c,16) for c in GLASS],prizes=[int(c,16) for c in PRIZES],
                groups=[int(c,16) for c in GROUPS])


def pilot():
    for i in VIEWS:
        samples={60}
        if i in (9,14,15,16,20,41,42,44,47,51,57,61):
            samples.update(range(0,61,5))
        if i==9:
            samples.update((7,8,14,16,22,23,29,31,37,38,44,46,52,53,59))
        if i in (14,15,16,20,57,61):
            samples.update((1,29,31,59))
        if i==14:
            samples.update((19,21,39,41))
        for tick in sorted(samples):
            yield pose(i,tick)


def seat(s,n):
    return (736+122*(n%3),691-147*(n//3)) if s['view']==17 else (366+259*(n%3),738-172*(n//3))


def ready(n):
    return 290+100*n,187


def between(a,b,t):
    return tuple(x+(y-x)*t for x,y in zip(a,b))


def marble(s,n):
    """Independent projection of the lift, transfer and return guide paths."""
    if s['back'] and n>=6:
        u=s['back']-(n-6)
        if u>=1:
            return INSIDE,PORT
        if u>0:
            return RETURNING,(between(seat(s,n),EXIT,2*u) if u<=.5 else between(EXIT,PORT,2*u-1))
    if s['seated']>=n+1:
        return SEATED,seat(s,n)
    dest=ready(n)
    if s['seated']>n:
        u=s['seated']-n
        target=seat(s,n)
        return MOVING,(dest[0]+(target[0]-dest[0])*(.5-.5*cos(pi*u)),dest[1]+(target[1]-dest[1])*u)
    if s['taken']>=n+1:
        return READY,dest
    if s['taken']>n:
        u=s['taken']-n
        pivot=(dest[0],306.)
        return LOADING,between(PORT,pivot,u/.68) if u<.68 else between(pivot,dest,(u-.68)/.32)
    return HIDDEN,PORT


def small_counts(s):
    seated=[n for n in range(8) if marble(s,n)[0]==SEATED]
    return [sum(n%3==c for n in seated) for c in range(3)]


@lru_cache(maxsize=80)
def tally(used,corrected):
    stop=min(30000,used) if corrected else used
    levels=bytes(stop//10000+int(i<stop%10000) for i in range(10000))
    groups=[sum(levels[i:i+2000]) for i in range(0,10000,2000)]
    return dict(used=used,accepted=stop,rejected=used-stop,groups=groups,
                layers=[sum(n>=level for n in levels) for level in range(1,5)],
                boundary=[levels[k] for k in (0,1999,2000,2767,2768,7999,8000,9999)],
                field=sha256(levels).hexdigest())


def number_path(n,t):
    j=TICKETS.index(n)
    x,y=720.,300.+177*j
    return between((x,y),(965.,y+(-46 if j==0 else 46)),t)


def summary():
    baseline=tickets.report()
    for k,corrected in (('table',False),('fixed',True)):
        r=tally(32768,corrected)
        assert r['groups']==baseline[k]['grouped'] and r['rejected']==baseline[k]['redraw']
    return baseline
