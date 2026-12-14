"""Deterministic walking and exploration on the same four-connected map."""
from math import atan2, degrees, floor
from route047 import COURT, DETOUR, neighbours, search, shared_arrows

START, GOAL = (1,3),(10,3)
BLUE, AQUA, GOLD, RED, GREEN = 0x2872b6,0x097d80,0xffbd40,0xf45e45,0x39ce94
GAME = {1,29,39}
CORRIDOR = tuple('............' if y==3 else '############' for y in range(8))
CORRIDOR = CORRIDOR[:3]+('#S........G#',)+CORRIDOR[4:]
SEARCHES = {(board,a):search(board,a) for board in (COURT,DETOUR,CORRIDOR) for a in (False,True)}
DIST, ARROWS = shared_arrows(COURT)
OPEN = SEARCHES[COURT,True][1]
CLOSED = SEARCHES[DETOUR,True][1]
FORK = (2,3)
assert OPEN[1]==CLOSED[1]==FORK
assert [len(SEARCHES[board,a][0]) for board in (COURT,DETOUR,CORRIDOR) for a in (False,True)]==[68,31,76,60,10,10]

def flow(start):
    path=[start]
    while path[-1]!=GOAL:
        path.append(ARROWS[path[-1]])
        assert DIST[path[-1]]==DIST[path[-2]]-1
    return path

LANES=[flow(p)for p in (START,(3,0),(1,6))]
def view(i):
    assert i not in GAME and 2<=i<=48
    return next(n for n,end in enumerate((7,16,25,28,35,38,46,48),1) if i<=end)
def span(i):
    if i in (15,26,33,38,44):return 0,90
    if i in (12,25,32,42,47):return 0,60
    if i in (7,10,16,18,22,24,28,34,45):return 0,0
    return 0,30
def cell(p):
    return p[1]*12+p[0]
def segment(a,b,color,arrow=False):
    return dict(a=cell(a),b=cell(b),color=color,arrow=arrow)
def actor(path,pos=0,color=GOLD):
    if len(path)==1:
        x,y=path[0]
        return dict(x=x,y=y,angle=25,phase=0.15,color=color)
    pos=max(0,min(len(path)-1,pos))
    j=min(len(path)-2,floor(pos))
    t=pos-j
    a,b=path[j:j+2]
    dx,dy=b[0]-a[0],b[1]-a[1]
    assert abs(dx)+abs(dy)==1
    return dict(x=a[0]+dx*t,y=a[1]+dy*t,angle=degrees(atan2(dy,dx)),phase=(pos*.5+.15)%1,color=color)

def pose(i,tick):
    v = view(i)
    end=span(i)[1]
    assert 0<=tick<=end
    t=tick/end if end else 1.
    def ramp(a,b):
        return max(0.,min(1.,(t-a)/(b-a)))
    board=COURT
    if (i==30 and t>=.4) or 31<=i<=34 or (i==36 and t<.65):board=DETOUR
    if i==35:board=CORRIDOR
    walls=[cell((x,y))for y,row in enumerate(board) for x,c in enumerate(row) if c=='#']
    color=[0x304e62 if (k+k//12)%2 else 0x35556a for k in range(96)]
    segments=[];tags=[];actors=[]
    def place(p,c):
        assert cell(p) not in walls
        color[cell(p)]=c
    def tag(p,value):
        tags.append(dict(pos=cell(p),value=value))
    def trail(path,col,limit=None,arrow=False):
        for a,b in list(zip(path,path[1:]))[:limit]:
            segments.append(segment(a,b,col,arrow))
    def walk(path,u=0,c=GOLD):
        actors.append(actor(path,u,c))
    target=START
    checked=steps=0
    graph=0
    wall=1.
    if i in (2,3):wall=0.
    if i==4:wall=ramp(.10,.55)
    if i<=7:
        if i in (3,4):
            graph=round(9*ramp(.08,.9)) if i==3 else 9
            target=(1+graph,3)
            if i==4 and t>.35:target=(5,3)
        if i>=5:
            cols=round(12*ramp(.05,.95)) if i==5 else 12
            for x in range(cols):
                for y in range(8):
                    if board[y][x]=='#':continue
                    for a in neighbours(board,(x,y)):
                        if a[0]<cols and cell(a)>cell((x,y)):
                            segments.append(segment((x,y),a,0x86e8d5))
            target=(4,3)
        walk([START])
    elif 8<=i<=18 or 25<=i<=35 or i==47:
        use_a=25<=i<=35 and not (i==27 and t<.5)
        settled,path=SEARCHES[board,use_a]
        if i==8:
            for a in neighbours(board,START):segments.append(segment(START,a,GOLD,True))
        elif i==30:
            trail(OPEN[:5],GOLD)
            target=(5,2)
        else:
            limit=len(settled)
            if i in (9,10,11):
                ring=0 if i==9 and t<.4 else 1 if i==9 else 2 if i==10 else 2+int(t*2.99)
                limit=sum(g<=ring for p,g,h in settled)
            if i==12:
                first=sum(g<=4 for p,g,h in settled)
                limit=first+round((len(settled)-first)*ramp(.02,.94))
            if i in (25,35):limit=1+round((len(settled)-1)*ramp(.08,.89))
            if i==31:limit=1+round(10*ramp(.08,.9))
            if i==32:limit=11+round((len(settled)-11)*ramp(.04,.94))
            checked=limit
            for p,g,h in settled[:limit]:
                place(p,AQUA if use_a else BLUE)
                if 9<=i<=12 and (g<=2 or i==11 and g<=4):tag(p,g)
            target=settled[limit-1][0]
            if i==17 or i==18:
                target=(0,3);place(target,RED)
            if i in (13,14,47):
                back=list(reversed(path))
                n=round(5*ramp(.32,.95)) if i==13 else 5+round(8*ramp(.08,.93)) if i==14 else round(13*ramp(.1,.84))
                trail(back,GOLD,n,True);target=back[n];steps=n
            if i in (15,16,26,27,28,33,34):
                trail(path,GOLD)
                d=(len(path)-1)*(ramp(.02,.94) if i in (15,26,33) else 1)
                walk(path,d)
                steps=floor(d)
                target=path[steps]
        if not actors:walk([START])
    elif 19<=i<=24:
        side=2 if i<23 else 0
        target=(side,3)
        if i>=20:wall=0
        if i>=21:
            segments.append(segment(START,target,GOLD,True))
            for x in range(side,10):color[cell((x,3))]=AQUA
            n=round((10-side)*ramp(.23,.94)) if i in (21,23) else 10-side
            for x in range(1,n+1):
                tag((side+x,3),x)
            steps=n
        walk([START])
    elif i<=38:
        if i==36:
            walk(OPEN[:2],ramp(0,.53))
            target=(5,2)
            if t<.65:trail(CLOSED[1:],0xb7c7f0)
        else:
            d=14*ramp(.02,.92) if i==38 else 0
            target=OPEN[1+min(12,int(d))]
            trail(CLOSED[1:],0xc3cafa)
            trail(OPEN[1:],GOLD,None if i==38 else round(12*ramp(.1,.85)))
            walk(CLOSED[1:],d,0xb8bdff)
            if d>0 and d<12:walk(OPEN[1:],d,GOLD)
            steps=floor(d)
    else:
        target=GOAL
        if i==40:
            for path,col in zip(LANES,[GOLD,GREEN,0xdab6ff]):
                trail(path,col,round((len(path)-1)*ramp(.02,.9)))
        if 41<=i<=43:
            for p,d in DIST.items():
                if i==41 and d or i==42 and d>round(max(DIST.values())*ramp(.04,.94)):continue
                if i==43 and d<=round(16*ramp(.04,.94)):continue
                place(p,AQUA);tag(p,d)
        if i in (43,44,45,46,48):
            for p,a in ARROWS.items():
                if i!=43 or DIST[p]<=round(16*ramp(.04,.94)):
                    segments.append(segment(p,a,0x93f5df,True))
        for path,col in zip(LANES,[GOLD,GREEN,0xdab6ff]):
            d=13*ramp(.03,.96) if i==44 else 0
            if i in (45,46):d=7 if i==45 else 7+2*ramp(.02,.76)
            if i==48:d=10*ramp(.1,.96)
            if d<=len(path)-1:walk(path,d,col)
    return dict(id=i,view=v,tick=tick,yaw=0,colors=color,walls=walls,wall=wall,
                segments=segments,actors=actors,tags=tags,target=cell(target),graph=graph,
                checked=checked,steps=steps)

def testposes():
    for i in range(2,49):
        if i in GAME:continue
        n=span(i)[1]
        for k in sorted({0,n//2,n,*([n//4,n*3//4] if n>=60 else [])}):
            yield pose(i,k)
