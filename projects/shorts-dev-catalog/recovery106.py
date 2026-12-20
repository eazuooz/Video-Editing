"""A table-sized training experiment for an original four-foot inspection platform.

Two vertical jacks support the left and right rails. Swivel pins run in slots
under the tilting deck. Shoes are fixed on the floor. Motion begins after all
four feet make contact. Neither falling nor free-space righting is simulated.
"""
from itertools import product
from math import atan2, degrees
from random import Random

STATES=tuple(product(range(9),repeat=2))
ACTIONS=tuple(product((-1,0,1),repeat=2))
WIDTH=60                 # cm between the two supports
TARGET=40                # cm height of deck centre
GOALS=('level','height','both')


def pose(state):
    if state not in STATES:
        raise ValueError('Outside jack travel')
    l,r=(10+5*x for x in state)
    return dict(left=l,right=r,height=(l+r)/2,tilt=degrees(atan2(r-l,WIDTH)))


def reached(state,goal):
    a,b=state
    if goal not in GOALS:raise ValueError(goal)
    flat=a==b
    high=(20+5*(a+b))==2*TARGET
    return flat if goal=='level' else high if goal=='height' else flat and high


def advance(state,action):
    if state not in STATES or action not in ACTIONS:raise ValueError('Illegal input')
    return tuple(max(0,min(8,x+d)) for x,d in zip(state,action))


def train(goal,seed=106,epochs=140):
    """Tabular Q learning. Each visit gets a single action drawn independently.

    The targets are terminal rewards, with a small time and motor use cost.
    No reference trajectory, hand-labelled next action or pose sequence.
    """
    rng=Random(seed)
    q={s:[0.]*len(ACTIONS) for s in STATES}
    active=[s for s in STATES if not reached(s,goal)]
    transitions=0
    for _ in range(epochs):
        rng.shuffle(active)
        for s in active:
            j=rng.randrange(len(ACTIONS))
            a=ACTIONS[j]
            end=advance(s,a)
            finished=reached(end,goal)
            reward=(12. if finished else 0.)-1-.1*sum(map(abs,a))
            target=reward if finished else reward+.92*max(q[end])
            q[s][j]+=.45*(target-q[s][j])
            transitions+=1
    # Deploy just the winning action in each visited state. No updates in playback.
    table={s:ACTIONS[max(range(9),key=q[s].__getitem__)] for s in active}
    return table,transitions


def play(table,start,limit=24):
    if start not in STATES:raise ValueError('Unknown initial pose')
    history=[start]
    for _ in range(limit):
        s=history[-1]
        if s not in table:break
        history.append(advance(s,table[s]))
    return history


def report():
    out={}
    for goal in GOALS:
        table,n=train(goal)
        histories=[play(table,s) for s in STATES]
        out[goal]=dict(updates=n,passed=sum(reached(h[-1],goal) for h in histories),
            worstSteps=max(len(h)-1 for h in histories),
            examples=[dict(start=list(s),trace=[pose(p) for p in play(table,s)])
                      for s in ((0,0),(2,6),(6,2),(8,4),(6,6))],
            table=[[*s,*table[s]] for s in sorted(table)])
    return out
