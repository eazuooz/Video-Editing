"""Resident poses and anchored slots for a three-fixture Unity kitchen."""
from math import radians, sin, cos, pi
from slots094 import START, FRIDGE, COUNTER, SEAT, use

SCENES=[[2,3],[4,5],[6,6],[7,7],[8,9],[10,11],[12,12],[13,14],[15,15],[16,17],[18,18],[19,20],[21,21],[22,22],[24,25],[26,26],[27,27],[28,28],[30,31],[32,32],[33,33],[35,35],[36,36],[37,37],[38,38],[39,39],[40,41],[42,42],[43,43],[44,45],[46,46],[47,48],[49,49],[50,51],[52,52],[53,53],[54,54],[56,56],[57,57],[58,59],[60,61],[63,63],[64,64]]
VIEWS={i:j for j,(a,b) in enumerate(SCENES,1) for i in range(a,b+1)}
TICKS={i:(56 if v in (1,2,8,10,12,14,16,20,21,23,24,27,32,35,36,43) else 32) for i,v in VIEWS.items()}
TAKEN=use(FRIDGE, START)[-1].state
SERVED=use(COUNTER, TAKEN)[-1].state
RESTED=use(SEAT, SERVED)[-1].state
BLOCKED=use(SEAT,SERVED,(SEAT.stand,))[0].state

def project(cam,pos,panel):
    pitch,yaw,span,*focus=cam
    a,b=radians(pitch),radians(yaw)
    x,y,z=(v-f for v,f in zip(pos,focus,strict=True))
    h=cos(b)*x-sin(b)*z
    v=cos(a)*y+sin(a)*(sin(b)*x+cos(b)*z)
    return 540+h*1080/span,270+540*panel-v*1080/span

def ease(t,a=0,b=1):
    u=min(max((t-a)/(b-a),0),1)
    return u*u*(3-2*u)

def lerp(a,b,t):
    return a+(b-a)*t

def between(a,b,t):
    return tuple(lerp(m,n,t) for m,n in zip(a,b,strict=True))

def pose(i,tick):
    v=VIEWS[i]
    if not 0<=tick<=TICKS[i]:
        raise ValueError("Bad phase")
    a,b=SCENES[v-1]
    t=(i-a+tick/TICKS[i])/(b-a+1)
    turn=0
    if v in (8,10):
        turn=ease(t,.2,.9)*90
    elif v==9:
        turn=90
    theta=radians(turn)
    front=(1+sin(theta),1-cos(theta))
    spot=(FRIDGE.stand if v in (8,9) else front)
    if 19<=v<=25:
        spot=COUNTER.stand
    if 26<=v<=37:
        spot=SEAT.stand
    focus=0 if v<19 else 1 if v<26 else 2
    if v>=38:
        focus=min(2,int(t*3)) if v in (38,39) else 0
        spot=(FRIDGE,COUNTER,SEAT)[focus].stand
    # Travel, turning and sitting do not advance the result until contact.
    actor=FRIDGE.stand
    yaw=walk=bend=0
    if v in (1,2,11,12,43):
        u=ease(t,.05,.65) if v in (1,12,43) else ease(t,.46,.85) if v==2 else 0
        target=(1,.237) if v==2 else FRIDGE.stand
        actor=between(START.tile,target,u)
        yaw=-63*(1-ease(t,.65,.94))
        walk=u*4
    if v==3:
        actor=(1,.237)
    if 4<=v<=10:
        actor=(.16,-.24)
        yaw=39
    if v==20:
        yaw=-90*ease(t)
    if v==21:
        u=ease(t,0,.8)
        actor=between(FRIDGE.stand,COUNTER.stand,u)
        yaw=-90*(1-ease(t,.8,.99))
        walk=u*4
    if v in (22,23,24,25,26):
        actor=COUNTER.stand
    if 27<=v<=32 or v in (36,37):
        u=ease(t,.03,.43) if v in (27,36) else 1
        yaw=180*ease(t,0,.10)-90*ease(t,.43,.65) if v in (27,36) else 90
        if v==32:
            bend=ease(t,.32,.79)
        else:
            bend=ease(t,.65,.94) if v in (27,36) else 1
        start=(0,-.42) if v==36 else COUNTER.stand
        if v==36:
            yaw=-120-150*ease(t,.43,.65)
        actor=between(start,SEAT.stand,u)
        walk=u*2
        actor=between(actor,(-1.95,-1),bend)
    if 33<=v<=35:
        actor=(0,-.42)
        yaw=-120
    if 38<=v<=42:
        actor=(.5,-1.1)
        yaw=26-72*ease(t) if v==38 else 145
    other=ease(t,.08,.8) if v==35 else 0
    blocked=33<=v<=35 and other<.8
    food=TAKEN.food if 17<=v<=24 else SERVED.food
    energy=RESTED.rest if v in (28,29,30,31,37) else BLOCKED.rest
    if v in (28,37) and t<.18:
        energy=0
    # A right hand follows a real hinge, then carries a single slice.
    door=ease(t,0,.54) if v==14 else 1 if v==15 else 1-ease(t,.37,.97) if v==16 else 0
    rad=radians(100*door)
    handle=(.55+.62*cos(rad),1.12,.54-.62*sin(rad))
    shelf=(1.134,1.06,.71)
    board=(-1.25,.98,.68)
    plate=(-.53,.98,.72)
    chest=(actor[0]+.205*cos(radians(yaw))+.36*sin(radians(yaw)),1.09,actor[1]-.205*sin(radians(yaw))+.36*cos(radians(yaw)))
    hand=(actor[0]+.23*cos(radians(yaw)),.82,actor[1]-.23*sin(radians(yaw)))
    bread=shelf
    if v==13:
        hand=between(hand,handle,ease(t))
    if v==14:
        hand=between(handle,(1.18,.98,.265),ease(t,.55,.98))
    if v==15:
        hand=between((1.18,.98,.265),shelf,.23*ease(t))
    if v==16:
        bread=between(shelf,chest,ease(t,.15,.54))
        hand=between(between((1.18,.98,.265),shelf,.23),bread,ease(t,0,.15))
    if 17<=v<=21:
        bread=hand=chest
    if v in (22,23):
        u=ease((v-22+t)/2)
        x,y,z=between(chest,board,u)
        hand=bread=(x,y+.16*sin(pi*u),z)
    if v==24:
        u=ease(t,.05,.94)
        x,y,z=between(board,plate,u)
        hand=bread=(x,y+.19*sin(pi*u),z)
    if v>=25:
        bread=plate
        if v==25:
            hand=between(plate,hand,ease(t))
    # Focus in for hand movements, then widen to read positions.
    if v in (1,2,11,12,43):
        cam=[29,-18,8.0,1.52,.87,.22]
    elif 3<=v<=10 or 13<=v<=18:
        cam=[24,-38 if v>=13 else -24,5.9,1,.99,.58]
    elif v in (19,20,21):
        cam=[31,-21,7.5,0,.88,.5]
    elif 22<=v<=25:
        cam=[36,-60,5.7,-1,.88,.48]
    elif 27<=v<=37:
        cam=[22,-22,6.7,-1.38,.78,-.64]
    else:
        cam=[27,-14,9.5,.04,.87,0]
    if v in (1,10,14,21,24,27,36,43):
        cam[1]+=5*sin(pi*t)
    return dict(view=v,id=i,tick=tick,step=focus,t=round(t,6),above=cam,below=[90,0,10,0,0,0],
        x=actor[0],z=actor[1],yaw=yaw,walk=walk,sit=bend,turn=turn,door=door,spot=list(spot),
        hand=list(hand),bread=list(bread),other=other,blocked=int(blocked),food=food,energy=energy)

def markers(s,k):
    x,z=s['x'],s['z']
    px,pz=s['spot']
    centre=[FRIDGE,COUNTER,SEAT][s['step']].center
    if k:
        return [(x,.07,z),(px,.05,pz),(centre[0],.03,centre[1])]
    pelvis=(x,.76-.22*s['sit'],z)
    if 13<=s['view']<=18 or 22<=s['view']<=25:
        return [pelvis,s['hand'],s['bread']]
    return [pelvis,(px,.07,pz),(centre[0],.8,centre[1])]

def testposes():
    for i,last in TICKS.items():
        for tick in (0,last//4,last//2,last*3//4,last):
            yield pose(i,tick)
