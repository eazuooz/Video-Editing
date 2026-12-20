"""Toy activity constraints, then a separate two-resident stool experiment.

A resident can sit, sip and watch TV together. Reading an open book needs
both hands and the gaze. In a separate exercise two residents each choose
one goal. Only sitting uses the stool. An extra deadlock trial adds a book.
All times, distances and conditions are original demonstration rules.
"""
from copy import deepcopy
from functools import lru_cache
from itertools import product

FPS,END=60,600
STEP,SPEED=30,2                    # decision ticks, centimetres per tick
REST,OTHER,CANCEL=120,60,30
HOME=(-120,240)                    # stool is at X=0
PEOPLE=(0,1)                       # A and B
ACTIONS=('sit','drink','stretch')
NEEDS=((8,5,3),(9,5,3))            # fatigue, thirst, stiffness
STOOL,BOOK=0,1
RESOURCES=('stool','book')
READING=('deadlock','ordered')
SOLO=('blocked','switch')
PAIR_CASES=('unsafe','reserve','retry','urgent','tie','cancel','leak',*READING)
CASES=SOLO+PAIR_CASES

# Each action restricts only certain channels. A nonempty intersection
# on every channel admits a simultaneous pose in this simple model.
DOMAINS={'posture':('stand','sit'),'left':('free','book'),
         'right':('free','cup','book'),'gaze':('away','tv','book')}
RULES={'sit':{'posture':'sit'},'drink':{'right':'cup'},'watch':{'gaze':'tv'},
       'read':{'left':'book','right':'book','gaze':'book'}}
TOGGLES=('sit','drink','watch')
REQUEST,PUT,GRIP,READ=60,90,120,150
TV=(-122,125,140)
CUP_UP,CUP_DOWN=(13,112,21),(37,83,42)
BOOK_DOWN,BOOK_UP=(-18,78,42),(0,101,32)
HALF_WIDTH=14


def intersection(active):
    """Return remaining choices for each independent pose channel."""
    allowed={k:list(v) for k,v in DOMAINS.items()}
    for a in active:
        if a not in RULES:
            raise ValueError('Unknown activity')
        for k,value in RULES[a].items():
            allowed[k]=[q for q in allowed[k] if q==value]
    return allowed


def conflicts(active):
    return [k for k,v in intersection(active).items() if not v]


def toggle_count(n):
    """Raw on/off settings including all off, before filtering for conflicts."""
    if type(n)!=int or not 0<=n<=63:
        raise ValueError('Expected a small nonnegative toggle count')
    return 1<<n


def _blend(a,b,t,lo,hi):
    u=max(0,min(1,(t-lo)/(hi-lo)))
    u=u*u*(3-2*u)
    return [round(x+(y-x)*u,4) for x,y in zip(a,b)]


def _solo(case,t):
    # The naive attempt refuses the entire addition if a channel conflicts.
    # In the sequenced trial, stopping drinking frees the logical action but
    # the right hand is still occupied until the cup reaches its coaster.
    requested=t>=REQUEST
    blocked=conflicts(TOGGLES+('read',))
    switched=requested and case=='switch'
    drop=[a for a in TOGGLES if conflicts((a,'read'))] if switched else []
    active=[a for a in TOGGLES if a not in drop]
    k=t if switched else 0
    if not switched:
        phase='refused' if requested else 'watch'
    else:
        phase='put' if t<PUT else 'reach' if t<GRIP else 'lift' if t<READ else 'read'

    cup=_blend(CUP_UP,CUP_DOWN,k,REQUEST,PUT)
    book=_blend(BOOK_DOWN,BOOK_UP,k,GRIP,READ)
    sides=[[book[0]+dx,*book[1:]] for dx in (-HALF_WIDTH,HALF_WIDTH)]
    if k<GRIP:
        hands=[_blend((-32,74,21),sides[0],k,PUT,GRIP),
               _blend(cup,sides[1],k,PUT,GRIP)]
        held=['free','cup' if k<PUT else 'free']
    else:
        hands=sides
        held=['book','book']
    if k>=READ and held==['book','book'] and not conflicts(active+['read']):
        active.append('read')
    return dict(case=case,tick=t,phase=phase,active=active,requested=requested,
                rejected=bool(requested and not switched and blocked),drop=drop,
                conflictIfAdded=conflicts(active+['read']),initialConflict=blocked,
                cupCm=cup,bookCm=book,handsCm=hands,held=held,
                cupTilt=_blend([35],[0],k,REQUEST,PUT)[0],
                bookTilt=_blend([0],[55],k,GRIP,READ)[0],
                gazeCm=_blend(TV,book,k,REQUEST,PUT),positionCm=[[0,0,0]],
                seatUsed='sit' in active)


def _single_report():
    options=[]
    for mask in range(toggle_count(len(TOGGLES))):
        active=[a for i,a in enumerate(TOGGLES) if mask&(1<<i)]
        options.append(dict(mask=mask,active=active,allowed=not conflicts(active),
                            blocksReading=conflicts(active+['read'])))
    phases={}
    for tick in range(READ+1):
        f=_solo('switch',tick)
        phases.setdefault(f['phase'],tick)
    return dict(threeToggles=toggle_count(3),twentyToggles=toggle_count(20),
                toggles=list(TOGGLES),options=options,
                requirements=deepcopy(RULES),before=intersection(TOGGLES),
                addingBook=intersection(TOGGLES+('read',)),keep=[a for a in TOGGLES if a in f['active']],
                stop=f['drop'],after=intersection(f['active']),phaseStart=phases,
                directRefusal=_solo('blocked',REQUEST)['rejected'])


def pairs():
    """Ordered intentions at a single decision. One of these exceeds capacity."""
    return [dict(a=a,b=b,seats=(a=='sit')+(b=='sit')) for a,b in product(ACTIONS,repeat=2)]


def choose(needs,available=True):
    """Select the strongest positive need, breaking ties in ACTIONS order."""
    allowed=[j for j,n in enumerate(needs) if n>0 and (available or j!=0)]
    return ACTIONS[max(allowed,key=needs.__getitem__)] if allowed else 'wait'


def _toward(x,goal,dt):
    return x+max(-SPEED*dt,min(goal-x,SPEED*dt))


@lru_cache(maxsize=len(CASES))
def _run(case):
    home=HOME if case!='tie' else (-120,120)
    x=list(home)
    action=['plan','plan']
    since=[0,0]
    needs=[list(q) for q in NEEDS]
    owners=[-1,-1]
    cancelled=[False,False]
    order=[(STOOL,),(STOOL,)]
    if case in READING:
        order=[(STOOL,BOOK),(BOOK,STOOL) if case=='deadlock' else (STOOL,BOOK)]
    rows=[]

    def start(i,mode):
        if action[i]!=mode:
            action[i],since[i]=mode,t

    def release(i):
        for j in range(len(owners)):
            if owners[j]==i:
                owners[j]=-1

    for t in range(0,END+1,STEP):
        # Complete actions first. A release can satisfy a request on the same
        # tick, even when a higher-numbered resident is the one leaving.
        for i in PEOPLE:
            mode,age=action[i],t-since[i]
            if mode=='walk' and i==0 and case in ('cancel','leak') and t==CANCEL:
                cancelled[i]=True
                if case=='cancel':
                    release(i)
                start(i,'leave')
            elif mode=='walk' and x[i]==0:
                start(i,'sit')
            elif mode=='sit' and age==REST:
                needs[i][0]=0
                release(i)
                start(i,'leave')
            elif mode in ('drink','stretch') and age==OTHER:
                needs[i][ACTIONS.index(mode)]=0
                start(i,'plan')
            elif mode=='leave' and x[i]==home[i]:
                start(i,'done')

        # Collect requests from the same snapshot. In the book experiment
        # at most one lock per resident is acquired in a decision round.
        request=[-1,-1]
        denied=[False,False]
        for i in PEOPLE:
            if action[i] not in ('plan','wait','hold'):
                continue
            want=choose(needs[i])
            if want!='sit':
                start(i,want)
            elif case=='unsafe':
                start(i,'walk')
            else:
                request[i]=next(k for k in order[i] if owners[k]!=i)

        for k in (STOOL,BOOK):
            ask=[i for i in PEOPLE if request[i]==k]
            if not ask:
                continue
            if owners[k]<0:
                # Nearest first with a stable ID tie-break. The urgent trial
                # ranks fatigue before distance, keeping every other rule.
                owners[k]=min(ask,key=lambda i:(-needs[i][0] if case=='urgent' else 0,
                                                abs(x[i]),i))
            for i in ask:
                if owners[k]==i:
                    start(i,'walk' if all(owners[q]==i for q in order[i]) else 'hold')
                else:
                    denied[i]=True
                    fallback=case in ('retry','cancel','leak','urgent')
                    start(i,choose(needs[i],False) if fallback else 'wait')

        waiting=[owners[request[i]] if action[i]=='wait' and denied[i] else -1 for i in PEOPLE]
        sitting=[i for i in PEOPLE if action[i]=='sit']
        goal=[0 if action[i]=='walk' else home[i] if action[i]=='leave' else x[i] for i in PEOPLE]
        rows.append(deepcopy(dict(case=case,tick=t,actions=action,since=since,needs=needs,
            owners=owners,request=request,denied=denied,waitingFor=waiting,
            deadlock=waiting==[1,0],stale=any(j>=0 and cancelled[j] for j in owners),
            occupants=sitting,conflict=len(sitting)>1,cancelled=cancelled,
            xCm=x,goalCm=goal,bookRequired=case in READING)))
        x=[_toward(x[i],goal[i],STEP) for i in PEOPLE]
    return tuple(rows)


def frame(case,tick):
    """60 Hz centimetres, +X right, +Y up, +Z forward. Solo hand positions
    are grip targets, gazeCm is the look target and tilt is in degrees.
    In paired trials the pose age is tick minus since. Requests describe
    the latest decision round. Ownership starts before
    walking. Seating lasts [arrival, arrival + REST). A single visit ends
    on completion or cancellation. No pathfinding or body collision solver.
    """
    if case not in CASES or type(tick)!=int or not 0<=tick<=END:
        raise ValueError('Unknown stool case or clock')
    if case in SOLO:
        return _solo(case,tick)
    j,dt=divmod(tick,STEP)
    f=deepcopy(_run(case)[j])
    f['tick']=tick
    x=[_toward(a,b,dt) for a,b in zip(f['xCm'],f['goalCm'])]
    f['xCm']=x
    f['positionCm']=[[a,0,0] for a in x]
    f['velocityCmPerTick']=[_toward(a,b,1)-a for a,b in zip(x,f['goalCm'])]
    return f


def _summary(case):
    rows=_run(case)
    def first(pred):
        return next((f['tick'] for f in rows if pred(f)),None)
    def starts(i,mode):
        return first(lambda f:f['actions'][i]==mode)
    return dict(
        initialCm=rows[0]['xCm'][:],ownerAtStart=rows[0]['owners'][STOOL],
        firstReservation=[first(lambda f:f['owners'][STOOL]==i) for i in PEOPLE],
        drink=[starts(i,'drink') for i in PEOPLE],stretch=[starts(i,'stretch') for i in PEOPLE],
        sit=[starts(i,'sit') for i in PEOPLE],leave=[starts(i,'leave') for i in PEOPLE],
        firstConflict=first(lambda f:f['conflict']),
        conflictTicks=STEP*sum(f['conflict'] for f in rows[:-1]),
        firstStale=first(lambda f:f['stale']),firstDeadlock=first(lambda f:f['deadlock']),
        completed=sum(q[0]==0 for q in rows[-1]['needs']) if not any(f['conflict'] for f in rows) else None,
        finalOwners=rows[-1]['owners'][:],finalWaits=rows[-1]['waitingFor'][:])


def report():
    combinations=pairs()
    return dict(fps=FPS,lastTick=END,single=_single_report(),
                decisionTicks=STEP,walkCmPerTick=SPEED,
                sitTicks=REST,personalTicks=OTHER,initialNeeds=[list(q) for q in NEEDS],
                actions=list(ACTIONS),pairs=combinations,orderedPairs=len(combinations),
                overCapacity=sum(p['seats']>1 for p in combinations),
                trials={case:_summary(case) for case in PAIR_CASES},
                scope='Single-resident toggles and ordered pairs of goals are separate counts. '
                      'Only deadlock and ordered need a shared book in the two-resident exercise. '
                      'Unsafe overlaps invalidate completion.')
