"""A deterministic paddle example. The remote player can move up on tick 3.
Coordinates are integer teaching units, independent of any game's netcode.
"""
from dataclasses import dataclass

@dataclass(frozen=True)
class State:
    tick:int=0
    ball:int=0
    direction:int=1
    paddle:int=0
    hit:bool=False

def advance(state,remote):
    if remote not in (0,1):
        raise ValueError('Expected a stop or up input')
    pos=state.ball+state.direction
    pad=state.paddle+remote
    # At tick four the ball passes at height 2. The paddle covers two units.
    hit=pos==4 and state.direction==1 and pad<=2<pad+2
    return State(state.tick+1,pos,-1 if hit else state.direction,pad,state.hit or hit)

def play(inputs,start=State()):
    history=[start]
    for remote in inputs:
        history.append(advance(history[-1],remote))
    return history

def simulate(changed=True,lateness=3,delay=0):
    if min(lateness,delay)<0 or max(lateness,delay)>4:
        raise ValueError('Outside this experiment')
    # Inputs 1 and 2 are known. The delayed packet reports tick 3.
    remote=[0,0,int(changed),0,0,0,0,0]
    arrival=3+lateness
    served=max(0,arrival-1-delay)
    known=play(remote)
    speculative=play([0]*served)
    wrong=served>=3 and remote[2]!=0
    restored=2 if wrong else served
    correct=speculative[:restored]+play(remote[restored:],speculative[restored])
    assert correct==known
    return dict(wallTick=arrival,delay=delay,simulated=served,previous=speculative,
                wrong=wrong,restored=restored if wrong else None,
                recomputed=served-restored,correct=correct)
