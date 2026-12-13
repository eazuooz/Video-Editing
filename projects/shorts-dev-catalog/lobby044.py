"""Illustrative four-seat racing lobby. Constants here are not Trackmania settings."""
from dataclasses import dataclass
from itertools import combinations

@dataclass(frozen=True)
class Entry:
    tag: str
    rating: int
    arrival: int
    ping: int

def eligible(roster,second,limit):
    if second<0 or limit<0:
        raise ValueError('Nonnegative search time and rating gap required')
    present=[r for r in roster if r.arrival<=second and r.ping<=80]
    return [group for group in combinations(present,4)
            if max(r.rating for r in group)-min(r.rating for r in group)<=limit]

def first_start(roster,widen):
    if len(set(p.tag for p in roster))!=len(roster):
        raise ValueError('Duplicate racer')
    for t in range(61):
        width=100 if widen and t>=10 else 50
        groups=eligible(roster,t,width)
        if groups:
            return dict(second=t,width=width,cars=[c.tag for c in groups[0]])
    return None

def expected(gap):
    """Smooth teaching approximation, with gap = opponent minus player."""
    return 1/(1+10**(gap/400))

def change(score,expectation,factor):
    if score not in (0,.5,1) or not 0<=expectation<=1 or factor<0:
        raise ValueError('Invalid score or model')
    return (score-expectation)*factor

cars=[Entry('A',1500,0,30),Entry('B',1520,0,32),Entry('C',1540,3,65),
      Entry('X',1503,4,190),Entry('D',1600,6,50),Entry('E',1550,25,48)]

def report():
    return dict(arrivals=[vars(c) for c in cars],strict=first_start(cars,False),
        widened=first_start(cars,True),scorePct=[round(expected(d)*100,2) for d in (0,100,400)],
        change=[change(x,.75,20) for x in (1,.5,0)])
