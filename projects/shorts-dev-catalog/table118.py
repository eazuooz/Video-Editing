"""One original tabletop experiment. No networking, engine, or capture on import."""
from functools import lru_cache
from hashlib import sha256
import math

import ink118 as ink


CUES = ((3,4), (5,7), (8,12), (13,16), (17,20), (21,24), (25,28), (31,33),
        (34,39), (40,43), (44,47), (48,51), (52,56), (57,61), (62,65))
VIEWS = {i:v for v,(a,b) in enumerate(CUES,1) for i in range(a,b+1)}
SMALL = ink.packet(10,10,width=1)+ink.packet(12,11,width=1)
BOARD = (266.,814.)
SIZE = 384.
BETA = math.radians(22)
Y0 = 333.
LENS = ((49, 30, 50, 31), (11, 10.5, 5, 4), (64, 28, 48, 38), (64, 12, 11, 7))
# Macro close-ups are square-pixel views of the same texture, without tilt.
DETAIL = {5:3, 8:0, 9:0, 10:1, 11:1, 12:1, 13:2}
MOTION = {3,4,6,11,13,14,17,18,19,25,26,27,28,31,34,38,40,44,45,49,50,53,55,56,
          57,60,61,63,64,65}


def board(rate=20,count=0,mode='line'):
    return dict(rate=rate,count=count,mode=mode)


def pose(i,tick,last=60):
    """Use a variable cue clock. count denotes ordered samples, including the first point."""
    if type(i) is not int or i not in VIEWS or type(tick) is not int or type(last) is not int or not 0 <= tick <= last or last <= 0:
        raise ValueError('Expected a valid 118 cue and tick')
    t = tick/last
    def step(lo,hi):
        return lo+(hi-lo)*tick//last
    view = VIEWS[i]
    a = b = board()
    x,y,stack,flight = 64.,12.,0,-1.
    if view == 1:
        start = 0 if i==3 else 3
        n = step(start,start+3)
        sending = tick<last
        a,b = board(count=n+int(sending)),board(count=n)
        stack = n
        if sending:
            flight = (3*tick%last)/last
    elif view == 2:
        if i==6:
            a=b=board(count=step(0,20))
        elif i==7:
            a=b=board(count=20)
    elif view == 3:
        a=b=board(count=1)
        if i==11:
            flight=t
    elif view == 4:
        n = step(1,2) if i==13 else 2
        a = board(count=n)
        b = board(count=1 if i==13 or (i==14 and tick<last) else 2)
        if i==14:
            flight=t
    elif view == 5:
        x,y = (64*t,0.) if i==17 else (64.,12*t) if i==18 else (64.,12.)
        n = int(i>=20 or (i==19 and 2*tick>=last))
        a=b=board(count=n)
    elif view == 6:
        a=b=board(count=1)
    elif view == 7:
        if i==25:
            a=board(count=2,mode='dots')
            b=board(count=1+int(tick==last),mode='dots')
        elif i==26:
            a=b=board(count=2,mode='dots' if 2*tick<last else 'line')
        else:
            a=b=board(count=step(2,12) if i==27 else step(12,20))
    elif view == 8:
        n = step(1,5) if i==31 else 5
        a,b = board(5,n,'dots'),board(5,n)
    elif view == 9:
        if i<=37:
            a,b=board(5,5),board(20,step(1,20) if i==34 else 20)
        else:
            a,b=board(20,20),board(60,step(1,60) if i==38 else 60)
    elif view in (10,11):
        n = step(1,2) if i==40 else 2
        a=board(2,n,'dots' if i<44 or (i==44 and 2*tick<last) else 'down')
        b=board(2,n,'dots' if i<45 or (i==45 and 2*tick<last) else 'line')
    elif view == 12:
        n = 0 if i==48 else step(0,2) if i==49 else 2
        a=b=board(2,n)
    elif view == 13:
        if i==52 or (i==53 and tick<last):
            a=board(count=12)
            if i==53:
                flight=t
        else:
            n = 12 if i<55 else step(12,13) if i==55 else step(13,20)
            a,b=board(20,n,'lost'),board(20,n,'resume')
    elif view == 14:
        n = step(12,20) if i==61 else 12
        a,b=board(20,n,'cold'),board(20,n,'warm')
        if i==57:
            flight=t
    elif view == 15:
        if i==63:
            a=board(count=step(0,12))
        elif i==64:
            a=board(count=12)
            b=board(20,12,'cold') if tick==last else board()
            flight=t
        elif i==65:
            n=step(12,20)
            a,b=board(count=n),board(20,n,'resume')
    return dict(id=i,view=view,tick=tick,last=last,t=t,x=x,y=y,stack=stack,flight=flight,
                boards=[a,b],lens=DETAIL.get(view,-1))


@lru_cache(maxsize=256)
def raster(rate,count,mode):
    """Independent Python byte image and accounting for each Unity state."""
    if rate not in (2,5,20,60) or not 0 <= count <= rate:
        raise ValueError('Unexpected sample count')
    data = (SMALL if rate==2 else ink.kite(rate))[:count*6]
    image,cursor,tag,hit,size,later = ink.WHITE,None,'',False,0,0
    if mode in ('lost','resume','cold','warm'):
        if rate!=20 or count<12:
            raise ValueError('Missing checkpoint')
        base,cursor = ink.paint(data[:72])
        tag = sha256(base).hexdigest()
        memo = {tag:base} if mode=='warm' else {}
        image,report = ink.snapshot(data,12,memo)
        hit,size,later=report['cacheHit'],report['imageBytes'],report['laterBytes']
        if mode=='lost':
            cursor = None
        resumed,cursor=ink.paint(data[72:],base,cursor)
        if mode!='lost' and image!=resumed:
            raise ValueError('Wrong continuation')
        image=resumed
    elif mode=='dots':
        for k in range(0,len(data),6):
            image,cursor=ink.paint(data[k:k+6],image)
    elif mode in ('down','line'):
        image,cursor=ink.paint(data,rounding=(lambda n,d:n//d) if mode=='down' else ink.nearest)
    else:
        raise ValueError('Unknown replay')
    summary = dict(ink=sum(x!=255 for x in image[::4]),cursor=list(cursor or (-1,-1)),content=tag,
                   hit=hit,imageBytes=size,laterBytes=later,stream=sha256(data).hexdigest(),
                   image=sha256(image).hexdigest(),bytes=len(data),last=list(data[-6:]))
    return image,summary


def result(s):
    rows = [raster(**p) for p in s['boards']]
    diff = sum(a!=b for a,b in zip(rows[0][0][::4],rows[1][0][::4]))
    return [item[1] for item in rows],diff


def project(s,j,x,y):
    """Coordinate (0,0) is the first pixel centre, increasing down the paper."""
    pile = 3*s['stack'] if j else 0
    return (BOARD[j]+(x-63.5)*3, Y0+((y-63.5)*3+18)*math.cos(BETA)-(42+pile)*math.sin(BETA))


def detail(s,j,x,y):
    if s['lens']<0:
        raise ValueError('No pixel loupe here')
    cx,cy,w,h=LENS[s['lens']]
    k=min(436/w,254/h)
    return BOARD[j]+(x-cx)*k,836+(y-cy)*k


def pilot():
    """Keep packet boundaries and animation poses, without repeating identical holds."""
    for i in VIEWS:
        ticks = {0,30,60} if i in MOTION else {60}
        if i in (3,4):
            ticks.update((10,19,20,29,39,40,50))
        if i in (6,27,28,31,34,38,49,56,61,63,65):
            ticks.update(range(0,61,6))
        if i in (19,25,26,40,44,45,53,55,64):
            ticks.update((29,59))
        if i==38:
            ticks.update((1,2,58,59))
        seen=set()
        for tick in sorted(ticks):
            s=pose(i,tick)
            key=(tuple((b['rate'],b['count'],b['mode']) for b in s['boards']),
                 s['x'],s['y'],s['flight'],tick if i in (25,26,40,50,60) else 0)
            if key not in seen:
                seen.add(key)
                yield s
