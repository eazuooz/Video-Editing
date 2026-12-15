"""Replay the maze generator; the adventurer marks the digger's current position."""
from maze061 import STORY, OTHER, pixel, hallway
from math import atan2, degrees, floor

SCENES = [range(a,b+1) for a,b in ((3,7),(10,15),(16,22),(25,31),(32,37),(40,45),(48,53),(54,59),(60,65))]
VIEWS = {i:v for v,scene in enumerate(SCENES,1) for i in scene}
GAME = set(range(1,68))-set(VIEWS)
ENDS = {scene[-1] for scene in SCENES}
TICKS = {i:48 for i in VIEWS}
TICKS.update({3:72,11:60,13:65,15:74,21:72,22:64,31:64,33:78,34:84,43:68,45:64,50:66,52:80,57:76,60:66,62:92})
CLOCK = set()
def span(i):
    return 0,TICKS[i]


def smooth(u):
    v=max(0,min(u,1))
    return v*v*(3-2*v)


def step_at(i,u):
    # The diverging branch in the second example is fixed, so it can be compared frame for frame.
    if i<=7:
        return 3+2*u if i==3 else 5
    if i<=30: return 0
    if i<=32: return u if i==31 else 1
    if i<=34: return (1 if i==33 else 3)+2*u
    if i<=42: return 5
    if i<=44: return 5+u if i==43 else 6
    if i<=49: return 6+u if i==45 else 7
    if i<=51: return 7+u if i==50 else 8
    if i<=59: return 8+2*u if i==52 else 10
    if i==60: return u
    if i==61: return 1+u
    return 2+2*(i-62)+2*u if i<=64 else 8


def pose(i,tick):
    if type(tick)!=int or not 0<=tick<=TICKS[i]:raise ValueError(tick)
    view=VIEWS[i]
    u=smooth(tick/TICKS[i])
    states=STORY if view<9 else OTHER
    t=step_at(i,u)
    index=floor(t)
    left=states[index]
    next_move=states[index+1]
    progress=t-index
    # A new passage is visible before the character steps on it. A return never closes one.
    opened=next_move if progress>0 and next_move.action=='dig' else left
    start=left.trail[-1]
    end=next_move.trail[-1]
    x,y=pixel(start)
    dx,dy=[v-p for v,p in zip(pixel(end),(x,y))]
    moving=smooth((progress-.19)/.81)
    if not progress and index>0:
        ax,ay=pixel(states[index-1].trail[-1])
        dx,dy=x-ax,y-ay
    angle=degrees(atan2(dx,-dy))
    poses=dict(id=i,view=view,tick=tick,u=u,step=index,progress=progress,
               seen=list(left.visited),trail=list(left.trail),options=list(left.options),
               halls=[a+7*b for a,b in (hallway(*edge) for edge in opened.passages)],
               px=x+moving*dx,py=y+moving*dy,facing=angle,
               stride=2*(index+moving)/1.30,blend=smooth(min(moving,1-moving)*7))
    # Top view for the nine districts. Move in on the central room, then pitch down over the board.
    floor_view=view in (2,3)
    focus=smooth(u) if i==21 else float(i==22)
    pitch=72 if floor_view else 58
    size=13.6-9.7*focus if floor_view else 9.6
    if i==7:
        size+=4*u
        pitch+=14*u
    if i==3: size-=1-u
    if i==25: pitch+=14*(1-u)
    if i>=56: pitch=70 if i>=57 else 58+12*u
    if i in (60,61,62,63,64): pitch=70
    poses.update(pitch=pitch,size=size,person=not floor_view and i>=3 and not (25<=i<28 or 56<=i<=59),
                 hallCount=(int(u*8.999) if i==57 else 0),
                 showTrail=(i<=55 and view not in (2,3) and not 25<=i<28) or 60<=i<=64)
    if floor_view:
        poses.update(phase=(i-10)+u,showTrail=False,seen=[],trail=[],options=[],halls=[],px=3.,py=3.)
    else: poses.update(phase=0.)
    return poses


def testposes():
    for i,length in TICKS.items():
        ticks={0,length//4,length//2,3*length//4,length}
        if i in (3,11,13,14,15,21,22,26,30,31,33,34,43,45,50,52,56,57,60,61,62):
            ticks.update(range(0,length,4))
        for tick in sorted(ticks):
            yield pose(i,tick)
