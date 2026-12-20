"""A one-way bakery line, measured in centimetres at 60 Hz.

The open run stops before a loaf crosses the outlet. The closed run
compresses the queue. It does not implement insertion or item removal.
"""
from dataclasses import dataclass
from itertools import accumulate

WIDTH=20
STEP=1
CASES={'open':([9,18,6,12,15],150),'closed':([9,18,6,12,15],15),
       'tight':([0]*5,15),'single':([],150),'crowd':([0]*19999,150)}


@dataclass
class Line:
    length:int
    lead:int
    gaps:list
    tail:int
    next_gap:int

    def positions(self):
        # Front edges, measured from inlet. The leading loaf is first.
        return list(accumulate((-(WIDTH+g) for g in self.gaps),initial=self.length-self.lead))

    def advance(self):
        if self.lead:
            self.lead-=STEP
        elif self.next_gap<len(self.gaps):
            self.gaps[self.next_gap]-=STEP
            # A closed gap cannot reopen without a new input or removal.
            while self.next_gap<len(self.gaps) and not self.gaps[self.next_gap]:
                self.next_gap+=1
        else:
            return 0
        self.tail+=STEP
        return 2


def start(case):
    gaps,lead=CASES[case]
    span=(1+len(gaps))*WIDTH+sum(gaps)
    size=max(360,span+lead+30)
    return Line(size,lead,gaps.copy(),size-span-lead,
                next((i for i,g in enumerate(gaps)if g),len(gaps)))


def direct(previous,end):
    front=[]
    for p in previous:
        v=min(p+STEP,end)
        front.append(v)
        end=v-WIDTH
    return front


def frame(case,tick):
    if case not in CASES or type(tick)!=int or not 0<=tick<=120:
        raise ValueError('Unknown bakery frame')
    a=start(case)
    writes=last=0
    for _ in range(tick):
        last=a.advance()
        writes+=last
    pos=a.positions()
    n=len(pos)
    assert a.tail==pos[-1]-WIDTH and a.lead+sum(a.gaps)+WIDTH*n+a.tail==a.length
    return dict(tick=tick,count=n,length=a.length,lead=a.lead,tail=a.tail,
                gaps=a.gaps[:5],front=pos[:6],last=pos[-1],movingSlot=a.next_gap if a.next_gap<n-1 else -1,
                writes=last,totalWrites=writes,individualVisits=tick*n,
                visibleReconstruction=min(n,6),blocked=a.lead==0,stopped=a.lead==0 and a.next_gap==n-1)


def report():
    return dict(start=frame('open',0),afterOneSecond=frame('open',60),
                stopped=frame('closed',75),oneTickMany=frame('crowd',1),
                counters='Position visits vs changed gap values. Excludes drawing and bookkeeping.',
                benchmark=False,measuredInGame=False)
