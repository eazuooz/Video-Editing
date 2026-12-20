"""An original clockwork mail depot. These are demonstration rules only.

A 5 by 3 grid is numbered left to right from the back row, starting at 0.
The mailbox stands just beyond tile 9. The courier must reach tile 9.
The overhead grabber can reach across occupied tiles. This is not pushing.
"""
from collections import deque
from functools import lru_cache
from typing import NamedTuple

FPS,STEP=60,30
START,DUE,END=30,270,330
OWNER=180
COLS,ROWS=5,3
CELLS=tuple(range(COLS*ROWS))
HOME,GOAL=5,9
TILE_CM,RISE_CM=100,180
BOX_CM=70
PERSON_WIDTH_CM,PERSON_HEIGHT_CM=50,135
CASES=('clear','detour','wait','wall','move','full')


def _initial(case):
    if case=='clear':
        return ()
    if case in ('detour','wait'):
        return (7,)
    return tuple(x for x in CELLS if x!=HOME and (case=='full' or x!=0))


def _free(person,boxes):
    return [x for x in CELLS if x!=person and x not in boxes]


def _search(person,boxes):
    """Shortest open path including both ends, then the entire reachable set."""
    prev={person:None}
    todo=deque([person])
    while todo:
        cell=todo.popleft()
        x,z=cell%COLS,cell//COLS
        for i,j in ((x+1,z),(x,z-1),(x,z+1),(x-1,z)):
            if not (0<=i<COLS and 0<=j<ROWS):
                continue
            k=j*COLS+i
            if k not in prev and k not in boxes:
                prev[k]=cell
                todo.append(k)
    path=[]
    if GOAL in prev:
        current=GOAL
        while current is not None:
            path.append(current)
            current=prev[current]
    return path[::-1],sorted(prev)


class Stage(NamedTuple):
    person: int
    boxes: tuple
    action: str
    target: int
    box: int
    reason: str
    arrived: int | None


@lru_cache(maxsize=len(CASES))
def _timeline(case):
    person,boxes=HOME,_initial(case)
    arrived=None
    states=[]
    for t in range(0,END+1,STEP):
        action,target,box,reason='ready',-1,-1,''
        if person==GOAL:
            if arrived is None:
                arrived=t
            action='delivered'
        elif t>=START:
            path,_=_search(person,boxes)
            if case=='wait' and 7 in boxes and person==6:
                # Keep the direct appointment route. The owner clears the
                # obstructing crate only after an independently scheduled wait.
                if t<OWNER:
                    action,reason='wait','ownerDue'
                else:
                    action,target,box='owner',2,boxes.index(7)
            elif path:
                action,target='walk',path[1]
            elif case in ('move','full'):
                free=_free(person,boxes)
                if person+1 in free:
                    # The next tile can be free even when a complete path is not.
                    action,target='walk',person+1
                elif free:
                    # Exactly one spare cell exists before each lift.
                    action,target,box='lift',free[0],boxes.index(person+1)
                else:
                    action,reason='blocked','noSpare'
            else:
                action,reason='blocked','noRoute'
        states.append(Stage(person,boxes,action,target,box,reason,arrived))
        if action=='walk':
            person=target
        elif box>=0:
            boxes=boxes[:box]+(target,)+boxes[box+1:]
    return tuple(states)


def position(cell):
    """Bottom centre in centimetres. +X right, +Y up, +Z toward the front row."""
    return [(cell%COLS)*TILE_CM,0,(cell//COLS)*TILE_CM]


def _mix(a,b,t):
    u=t*t*(3-2*t)
    return [round(p+(q-p)*u,4) for p,q in zip(a,b)]


def frame(case,tick):
    """A slot reserves its source until its last step completes. The empty
    target is reserved for just that action. No other motion can use it.
    """
    if case not in CASES or type(tick) is not int or not 0<=tick<=END:
        raise ValueError('Unknown route or invalid 60 Hz tick')
    index,phase=divmod(tick,STEP)
    s=_timeline(case)[index]
    p=position(s.person)
    boxes=[position(x) for x in s.boxes]
    if s.action=='walk':
        p=_mix(p,position(s.target),phase/STEP)
    if s.box>=0:
        a,b=boxes[s.box],position(s.target)
        up,over=[a[0],RISE_CM,a[2]],[b[0],RISE_CM,b[2]]
        leg,k=divmod(phase,10)
        points=(a,up,over,b)
        boxes[s.box]=_mix(points[leg],points[leg+1],k/10)
    at=s.arrived if s.arrived is not None else tick
    return dict(case=case,tick=tick,action=s.action,reason=s.reason,phase=phase,
                person=s.person,cells=list(s.boxes),free=_free(s.person,s.boxes),
                box=s.box,target=s.target,personCm=p,boxesCm=boxes,
                arrived=s.arrived,lateTicks=max(0,at-DUE),
                onTime=s.arrived<=DUE if s.arrived is not None else False if tick>=DUE else None)


def report():
    trials={}
    for case in CASES:
        stages=_timeline(case)
        route,reach=_search(HOME,stages[0].boxes)
        last=frame(case,END)
        moves=[dict(tick=i*STEP,box=s.box,source=s.boxes[s.box],target=s.target)
               for i,s in enumerate(stages) if s.box>=0]
        walked=[HOME]+[s.target for s in stages if s.action=='walk']
        trials[case]=dict(boxCount=len(last['cells']),initialPath=route,reachable=reach,
                          startFree=_free(HOME,stages[0].boxes),endFree=last['free'],
                          moves=moves,walked=walked,steps=len(walked)-1,
                          waitTicks=STEP*sum(s.action in ('wait','owner') for s in stages),
                          arrived=last['arrived'],onTime=last['onTime'],reason=last['reason'])
    return dict(fps=FPS,columns=COLS,rows=ROWS,start=START,due=DUE,lastTick=END,
                slot=STEP,ownerStarts=OWNER,home=HOME,goal=GOAL,clearanceCm=RISE_CM-PERSON_HEIGHT_CM,
                trials=trials,scope='Single courier and overhead grabber on a fixed demonstration board.')
