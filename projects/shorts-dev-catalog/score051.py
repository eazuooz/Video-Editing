"""Room sockets, corridors and pedestrian tracks for the nine bakery demonstrations."""
import math
from bakery051 import (
    ENTRY, FINISH, SIDE_KEY, UNREACHABLE_KEY, LOCK, CRATE, CORNER, deliver, flood, room_tiles,
)
from rooms051 import (
    EAST, WEST, NORTH, SOUTH, backtrack_demo, broken, connect, generate, trace, seams_match, tile_path,
)

GAME = {1, 2, 7, 25, 34, 51}
ENDS = (6, 12, 17, 24, 30, 35, 41, 45, 50)
HOUSE = generate(5)
MAIN = HOUSE['path']
STEPS = tile_path(room_tiles(False))
KEY_TRIP = deliver(room_tiles(False), SIDE_KEY)
FIRST_KEY = KEY_TRIP.index((SIDE_KEY, True))
GATE = KEY_TRIP.index((LOCK, True))
CHANGE = backtrack_demo()
TICKS = {
    3:36, 4:42, 5:60, 6:42,
    8:36, 9:48, 10:42, 11:54, 12:84,
    13:48, 14:42, 15:130, 16:54, 17:40,
    18:36, 19:42, 20:54, 21:80, 22:48, 23:84, 24:84,
    26:48, 27:46, 28:48, 29:60, 30:90,
    31:48, 32:60, 33:50, 35:56,
    36:36, 37:48, 38:68, 39:60, 40:48, 41:0,
    42:36, 43:68, 44:46, 45:150,
    46:60, 47:56, 48:72, 49:152, 50:68,
}


def view(i):
    if i not in TICKS:
        raise ValueError(i)
    return next(k for k, last in enumerate(ENDS, 1) if i <= last)


def span(i):
    view(i)
    return 0, TICKS[i]


def smooth(t, a=0., b=1.):
    u = min(1., max(0., (t-a)/(b-a)))
    return u*u*(3.-2.*u)


def centre(i):
    return i%4*5+2, i//4*5+2


def track(nodes, at):
    if len(nodes)<2 or not 0 <= at <= len(nodes)-1:
        raise ValueError((len(nodes), at))
    j = min(int(at),len(nodes)-2)
    x,y = nodes[j]
    dx,dy = nodes[j+1][0]-x,nodes[j+1][1]-y
    assert abs(dx)+abs(dy)==1
    return x+(at-j)*dx, y+(at-j)*dy, math.degrees(math.atan2(dx,-dy))


def stroll(s, nodes, at, moving=False):
    x,y,a = track(nodes, at)
    pace = min(1., at*2., (len(nodes)-1-at)*2.) if moving else 0.
    s.update(person=True, px=x, py=y, facing=a, stride=at/1.30, blend=pace,
             trail=[ty*20+tx for tx,ty in nodes[:int(at)+1]])


def lens(s, x, y, size, pitch, yaw=0.):
    s.update(cx=x, cy=y, size=size, pitch=pitch, yaw=yaw)


def pose(i,tick):
    v = view(i)
    limit = TICKS[i]
    if not 0 <= tick <= limit:
        raise ValueError((i,tick))
    t = tick/limit if limit else 1.
    u = smooth(t,.05,.92)
    masks = [0]*16
    s = dict(id=i, view=v, tick=tick, u=u, masks=masks, corners=HOUSE["corner"], branches=[r for edge in HOUSE["branches"] for r in edge], mark=0, branchCount=0,
             route=[], progress=0., trail=[], flood=[], depth=-1, passable=False,
             person=False, px=2., py=2., facing=90., stride=0., blend=0.,
             crateX=12., crateY=4., crateH=0., keyX=16., keyY=17., keyH=1.,
             hasKey=False, gateOpen=False, socket=-1, attempt=0, candidates=0)
    lens(s,9.5,9.5,24.,61.)
    if v==1:
        # The west threshold does not move when a five-wide room is replaced by a seven-wide hall.
        masks[0],masks[1] = EAST,WEST
        hall = i==5 and u>=.44 or i==6
        s['mark'] = 1 if hall else 0
        lens(s,7 if i<5 else 7.65,2,8.8 if i<5 else 10.8,45.,-16+15*u if i==3 else -1.)
        if i==4:
            s['progress']=u
        elif i==6:
            lens(s,7.65-2.1*u,2,10.8+2*u,45.+10*u,-1+9*u)
            s['progress']=1.
    elif v==2:
        lens(s,4.5,2,11.8,46.,8.-8.*u if i==8 else 0.)
        masks[0] = EAST if i>10 or i==10 and u>=.38 else 0
        masks[1] = WEST if i==12 and u>.21 else SOUTH
        s['mark'] = int(masks[1]==WEST)
        nodes=[(x,2) for x in range(2,8)]
        at=0 if i<=10 else 1.86*u if i==11 else 1.86+3.14*smooth(t,.3,.94)
        stroll(s,nodes,at,i in (11,12) and 0<t<.95 and (i==11 or t>.3))
    elif v==3:
        s['masks']=broken()
        nodes = [(x,2) for x in range(2,8)]+[(7,y) for y in range(3,8)]+[(x,7) for x in range(8,13)]
        s['route']=[0,1,5,6]
        s['progress']=3*u if i==15 else 3. if i>15 else 0.
        stroll(s,nodes,5*s['progress'],i==15)
        s['mark']=int(i>=16)
        if i==14:
            lens(s,9.5-u*.3,9.5-u*.3,24.-.65*u,61.)
        if i==15:
            k=smooth(t,0,.32)
            lens(s,9.2+.3*k,9.2+.3*k,23.35+.65*k,61.)
    elif v==4:
        a,b = {21:(0,3),22:(3,4),23:(4,7),24:(7,10)}.get(i,(0,0))
        progress=a+(b-a)*u
        s['route']=MAIN
        s['masks']=trace(MAIN[:math.ceil(progress)+1])
        s['progress']=progress
        s['socket']=min(2,int(u*3)) if i==20 else (MAIN[b] if i>=21 else -1)
        s['mark']=int(i==19)
    elif v==5:
        lens(s,11.4,3.1,10.8,56.,-6.)
        masks[1]=EAST
        masks[2]=WEST|SOUTH if i>=29 or i==28 and u>.36 or i==26 else WEST|EAST
        masks[6]=NORTH
        s['mark']=int(bool(masks[2]&SOUTH))
        shift = 1. if i==30 else u if i==29 else 0.
        s.update(crateX=11.+2*shift,crateY=1.,crateH=math.sin(math.pi*shift)*1.2)
        nodes=[(x,2) for x in range(9,13)]+[(12,y) for y in range(3,7)]
        if i==30:
            stroll(s,nodes,7*u,True)
        s['route']=[1,2,6] if s['mark'] else [1,2]
        s['progress']=len(s['route'])-1
    elif v==6:
        layout=trace(MAIN)
        n=int(u>.32) if i==31 else 1+int(u>.15)+int(u>.65) if i==32 else 3
        for a,b in HOUSE['branches'][:n]:
            connect(layout,a,b)
        s.update(masks=layout,route=MAIN,progress=10.,branchCount=n,mark=7 if i>=33 else -1,
                 socket=HOUSE['secretCandidate'] if i==35 else -1)
    elif v==7:
        lens(s,9.,4.2,16.55,57.)
        masks[0]=EAST
        trial=0 if i<=37 or i==38 and u<.46 else 1
        masks[1]=WEST if i==36 else CHANGE[trial]['atOne']
        s.update(attempt=trial,candidates=3 if i>=40 or i==39 and u>.52 else 7)
        if i>=40:
            masks[2]=WEST|SOUTH
        s['route']=[0,1,2] if trial else [0,1]
        s['progress']=1.+(u if i==40 else float(i>40))
    elif v==8:
        s['masks']=HOUSE['masks']
        if i in (44,45):
            zoom = u if i==44 else 1.-smooth(t,.26,.74)
            lens(s,9.5+2.5*zoom,9.5-5.5*zoom,24.-14.*zoom,61.-8.*zoom)
        open_path = i==45 and t>=.26
        shift = smooth(t,.0,.26) if i==45 else 0.
        s.update(crateX=12.+shift,crateY=4.-shift,crateH=math.sin(shift*math.pi)*1.55)
        arrivals=flood(room_tiles(not open_path))
        depth = -1 if i==42 else int(u*max(arrivals.values())) if i==43 else max(arrivals.values())
        if open_path:
            depth=int(smooth(t,.26,.96)*max(arrivals.values()))
        lit=[y*20+x for (x,y),a in arrivals.items() if a<=depth]
        s.update(flood=lit,depth=depth,passable=FINISH[1]*20+FINISH[0] in lit)
    elif v==9:
        s.update(masks=HOUSE['masks'],crateX=13.,crateY=3.)
        if i in (46,47):
            k=u if i==46 else 1.
            lens(s,9.5+5*k,9.5+6.8*k,24.-13.*k,61.-10*k)
            end=STEPS.index(LOCK)-1
            stroll(s,STEPS,end)
        if i==48:
            k=smooth(t,0,.38)
            lens(s,14.5-5*k,16.3-6.8*k,11.+13.*k,51.+10*k)
            shift=smooth(t,.36,.94)
            s.update(keyX=16.-14*shift,keyY=17.-10*shift,keyH=1.+math.sin(math.pi*shift)*2.)
            if t>=.38:
                # Replay the successful route after moving the key. The dotted trail shows the prefix.
                stroll(s,[p for p,k in KEY_TRIP],FIRST_KEY-5)
        if i in (49,50):
            if i==49:
                # Pause briefly for the pickup, then return past the same junction.
                at=FIRST_KEY-5 + 5*smooth(t,.01,.23) + (GATE-FIRST_KEY)*smooth(t,.29,.96)
                zoom=smooth(t,.0,.15)*(1.-smooth(t,.32,.66))
                lens(s,9.5-6*zoom,9.5+.9*zoom,24.-11.*zoom,61.-6*zoom)
            else:
                at=GATE+(len(KEY_TRIP)-1-GATE)*u
            nodes=[p for p,k in KEY_TRIP]
            stroll(s,nodes,at,.01<t<.23 or .29<t<.96 if i==49 else .05<t<.92)
            s.update(keyX=SIDE_KEY[0],keyY=SIDE_KEY[1],hasKey=at>=FIRST_KEY,gateOpen=at>GATE-1)
            if i==50:
                lens(s,9.5+5*u,9.5+6.8*u,24.-13.*u,61.-10*u)
    if v in (3,4,6,8,9):
        assert seams_match(s['masks'])
    return {k:round(a,6) if type(a) is float else a for k,a in s.items()}


def testposes():
    for i,d in TICKS.items():
        marks={0,d//2,d}
        if d>=60:
            marks.update([d//4,3*d//4])
        if i in (12,15,29,30,38,45,48,49):
            marks.update(range(0,d+1,12))
        for k in sorted(marks):
            yield pose(i,k)
