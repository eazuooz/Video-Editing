"""201. A one-lane warehouse experiment, independent of any game's solver.

Ground agents are horizontal discs. X is along the aisle, Y is height, Z is
across it. Integrate on a 2.5 cm grid to make tangency and integer commands
unambiguous. Narrow aisles, straight paths, a motor speed and tie breaks are
choices of this toy model. No path search around walls or crowd AI.
"""
from functools import lru_cache


HZ,END=60,188
UNIT=40                              # integer steps per metre
LIMIT,HALF=120,20                    # warehouse ends and aisle sides
RADIUS=14
SPAN=2*RADIUS
START=84                             # workers start at +/- 2.10 m
WALL=6                               # solid gate covers -0.15 to +0.15 m
STOP=84
SWITCH,RESUME=76,132
SCENES=('ordinary','haul','stop','queue','gather','return','walkthrough','wall','air')
JOBS=('gather','return')


def _tick(tick):
    if type(tick)!=int or not 0<=tick<=END:
        raise ValueError('Expected an integer 60 Hz tick in 0..188')


def ignores(kind,order):
    """Unit contact only. A worker's resource order suffices, regardless of its neighbour."""
    if kind not in ('worker','guard') or order not in ('move','stand','gather','return','stop'):
        raise ValueError('Expected a ground unit and a ground order')
    return kind=='worker' and order in JOBS


def clear(a,b,wall=False,fixed=()):
    """Swept centre segment on the aisle axis, allowing exact tangency."""
    if (type(a)!=int or type(b)!=int or type(wall)!=bool or
            not isinstance(fixed,(tuple,list)) or any(type(x)!=int for x in fixed)):
        raise ValueError('Use integer grid locations and a boolean gate')
    lo,hi=sorted((a,b))
    if lo<-LIMIT+RADIUS or hi>LIMIT-RADIUS:
        return False
    if wall and not (hi<=-WALL-RADIUS or lo>=WALL+RADIUS):
        return False
    return all(hi<=p-SPAN or lo>=p+SPAN for p in fixed)


def vacancies(at,wall=False,fixed=()):
    """Find two reachable, non-overlapping slots after stopping on the same spot.

    Grow a symmetric radius until a pair fits. Then minimize total travel and
    send each worker toward its original side on ties, so a stop visibly
    differs from carrying on through. A slot across a wall or unit is invalid.
    """
    if not clear(at,at,wall,fixed):
        raise ValueError('Both workers need a reachable starting position')
    for radius in range(SPAN//2,SPAN+1):
        options=[]
        for east in range(SPAN-radius,radius+1):
            a,b=at+east,at+east-SPAN
            if clear(at,a,wall,fixed) and clear(at,b,wall,fixed):
                options.append((abs(a-at)+abs(b-at),-east,a,b))
        if options:
            _,_,right,left=min(options)
            return left,right
    raise ValueError('No reachable pair of free slots')


def _orders(scene,t):
    if scene=='stop' and t>=STOP:
        return 'stop','stop'
    if scene in ('haul','stop'):
        return 'gather','return'
    if scene=='ordinary':
        return 'move','move'
    first=('gather' if scene in ('gather','wall') or
           (scene=='walkthrough' and SWITCH<=t<RESUME) else 'return' if scene=='return' else 'move')
    return (first,) if scene=='wall' else (first,'stand')


def _step(x,target):
    return x+int(x<target)-int(x>target)


@lru_cache(maxsize=len(SCENES))
def _history(scene):
    """An order at t governs (t,t+1]. Stop restores checks at t=84 before recovery."""
    if scene not in SCENES or scene=='air':
        raise ValueError('Expected a ground example')
    pair=scene in ('ordinary','haul','stop')
    wall=scene=='wall'
    direction=-1 if scene=='return' else 1
    kinds=('worker',) if wall else ('worker','worker' if pair else 'guard')
    x=(-direction*START,) if wall else (-direction*START,START if pair else 0)
    goal=tuple(-p for p in x)
    result=[]
    seats=()
    for t in range(END+1):
        orders=tuple('stand' if x[i]==goal[i] and order!='stop' else order
                     for i,order in enumerate(_orders(scene,t)))
        skip=tuple(ignores(kind,order) for kind,order in zip(kinds,orders,strict=True))
        if scene=='stop' and t==STOP:
            assert x[0]==x[1]
            seats=vacancies(x[0])
        target=seats or goal
        proposed=tuple(_step(a,b) for a,b in zip(x,target,strict=True))
        cause='none'
        if not all(clear(a,b,wall) for a,b in zip(x,proposed,strict=True)):
            cause='wall'
        elif len(x)==2 and not any(skip):
            old=x[1]-x[0]
            new=proposed[1]-proposed[0]
            # Reject overlap or exchange even if a changed stride could jump
            # over a unit. Existing overlap may only decrease during recovery.
            if seats and abs(old)<SPAN:
                if not abs(new)>abs(old):
                    raise ValueError('Recovery must open up space')
            elif abs(new)<SPAN or old*new<0:
                cause='unit'
        nxt=proposed if cause=='none' else x
        result.append((kinds,x,orders,skip,seats,nxt,cause))
        x=nxt
    return tuple(result)


def frame(scene,tick):
    """Return a fresh drawing state in metres. The displayed speed, block
    and filtering describe the next integration interval from this instant.
    """
    _tick(tick)
    if scene=='air':
        return air_frame(tick)
    if scene not in SCENES:
        raise ValueError('Unknown warehouse test')
    kinds,x,orders,skip,seats,nxt,cause=_history(scene)[tick]
    gap=(abs(x[0]-x[1])-SPAN)/UNIT if len(x)==2 else None
    units=[]
    for j,kind in enumerate(kinds):
        units.append(dict(id=j,kind=kind,order=orders[j],xyz=[x[j]/UNIT,0.,0.],
                          cargo=kind=='worker' and (j==1 or scene=='return'),
                          ignoresUnits=skip[j],vx=(nxt[j]-x[j])*HZ/UNIT))
    return dict(scene=scene,tick=tick,seconds=tick/HZ,units=units,wall=scene=='wall',
                block=cause,testUnits=len(x)==2 and not any(skip),gap=gap,
                overlapping=gap is not None and gap<0,
                recovering=bool(seats) and seats!=x,targets=[s/UNIT for s in seats])


def air_frame(tick):
    """Separate illustration. Two aerial lamps share a beacon destination.
    No ground commands, blocking rule, damage or combat model is involved.
    """
    _tick(tick)
    d=max(START-tick,0)
    units=[dict(id=i,kind='lamp',order='rally',xyz=[sign*d/UNIT,2.5,0.],
                vx=-sign*HZ/UNIT if d else 0.) for i,sign in enumerate((-1,1))]
    return dict(scene='air',tick=tick,seconds=tick/HZ,units=units,
                coincident=d==0,testUnits=False,groundRuleApplied=False)


def report():
    def first(scene,key,value=True):
        return next((t for t in range(END+1) if frame(scene,t)[key]==value),None)
    def xs(scene,t):
        return [u['xyz'][0] for u in frame(scene,t)['units']]
    overlaps=[t for t in range(END+1) if frame('haul',t)['overlapping']]
    settled=next(t for t in range(STOP,END+1) if not frame('stop',t)['recovering'])
    return dict(hz=HZ,end=END,speed=HZ/UNIT,radius=RADIUS/UNIT,
                aisleWidth=2*HALF/UNIT,maxSideSeparation=2*(HALF-RADIUS)/UNIT,
                start=xs('ordinary',0),ordinary=dict(blocked=first('ordinary','block','unit'),
                                                    final=xs('ordinary',END)),
                haul=dict(overlap=[overlaps[0],overlaps[-1]],ticks=len(overlaps),
                          aligned=START,arrival=2*START,final=xs('haul',END)),
                stop=dict(order=STOP,settled=settled,slots=xs('stop',settled)),
                guard=dict(blocked=first('queue','block','unit'),at=xs('queue',END),
                           gather=xs('gather',END),returning=xs('return',END)),
                walkthrough=dict(gather=SWITCH,aligned=SWITCH+SPAN,resume=RESUME,final=xs('walkthrough',END)),
                wall=dict(blocked=first('wall','block','wall'),final=xs('wall',END)),
                air=dict(together=first('air','coincident'),usesGroundRule=False),
                gameImplementationMeasured=False)
