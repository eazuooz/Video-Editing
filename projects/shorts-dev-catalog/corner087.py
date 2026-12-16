"""Two camera centres at the same height and a photo request in a toy network."""
from dataclasses import dataclass
from fractions import Fraction


def ticks(n):
    if type(n) is not int or n < 0:
        raise ValueError("Expected whole nonnegative ticks")
    return n


def runner(t):
    # Cross x=0 between -1/0 and again between 11/12, before returning left.
    dx = min(2*t+1, 23-2*t)
    return (.16 * max(-11,dx), 3.0)


WATCHER = (0., -3.)


def opening(a, b):
    """At z=0 the wall covers x<=0. Test the segment in either direction."""
    if a[1]*b[1] >= 0:
        raise ValueError("Centres must straddle the wall")
    return (a[0]*b[1]-a[1]*b[0])/(b[1]-a[1])


@dataclass(frozen=True)
class Photo:
    outgoing: int = 2
    incoming: int = 3
    display: int = 1
    back: int = 3

    def __post_init__(self):
        for value in (self.outgoing,self.incoming,self.display,self.back):
            ticks(value)

    @property
    def delay(self):
        return self.outgoing + self.incoming + self.display

    def at(self, tick):
        # A is locally simulated. B is standing still throughout the trial.
        a = runner(tick)
        host = runner(tick-self.outgoing)
        displayed = runner(tick-self.delay)
        return dict(a=opening(a, WATCHER)>0, host=opening(host,WATCHER)>0,
                    b=opening(WATCHER,displayed)>0)

    def photo(self, tick, limit):
        arrival = tick+self.back
        recorded = tick-self.display-self.incoming
        read_at = max(arrival-ticks(limit),recorded)
        return dict(button=tick, arrival=arrival, image=tick-self.delay,
                    record=recorded, age=arrival-recorded, limit=limit,
                    read=read_at, shown=self.at(tick)['b'], now=self.at(arrival)['host'],
                    accepted=self.at(read_at)['host'])

    def bounds(self):
        rows = [self.at(t) for t in range(13+self.delay)]
        spans = {}
        for name in ('a','host','b'):
            frames = [t for t, row in enumerate(rows) if row[name]]
            spans[name] = [frames[0],frames[-1]+1]
        return spans


def experiment():
    baseline=Photo()
    data=baseline.bounds()
    assert data==dict(a=[0,12],host=[2,14],b=[6,18])
    original=baseline.photo(16,7)
    clipped=baseline.photo(16,5)
    assert original['accepted'] and not original['now'] and original['shown']
    assert not clipped['accepted'] and original['age']==7
    cases=[]
    for d in (1,3,6):
        p=Photo(incoming=d,back=d)
        cases.append(dict(leg=d,watchRtt=2*d,frames=p.delay,ms=round(float(Fraction(1000*p.delay,60)),2),
                          bounds=p.bounds(),history=2*d+p.display))
    return dict(rate=60,baseline=data,full=original,capped=clipped,symmetricExamples=cases)
