"""Optional cliff detours. Picking up the gem and keeping it are distinct events."""
from dataclasses import dataclass
from math import isfinite

@dataclass(frozen=True)
class Crossing:
    reached: int = 0
    pending: int = 0
    secured: int = 0

def route(path, bonus=3):
    """Return a trace. On the ledge the optional gems are banked together."""
    if type(bonus) is not int or bonus<1:
        raise ValueError('Use a positive number of gems')
    trace=[Crossing()]
    if path=='bridge':
        return trace+[Crossing(1,0,1)]
    if path not in ('leap','fall'):
        raise ValueError('Unknown crossing')
    trace.append(Crossing(bonus,bonus,0))
    trace.append(Crossing(bonus,0,bonus if path=='leap' else 0))
    return trace

def expected_gems(probability, bonus):
    if not isfinite(probability) or not 0<=probability<=1:
        raise ValueError('Landing rate must be between zero and one')
    return probability*route('leap',bonus)[-1].secured

def timed_return(remaining, travel):
    if not all(isfinite(x) and x>=0 for x in (remaining,travel)):
        raise ValueError('Use finite nonnegative seconds')
    # In this model the bridge retracts on the last tick.
    return travel<remaining

def result():
    return dict(paths={name:[vars(s) for s in route(name)] for name in ('bridge','leap','fall')},
                meanAtHalf=[expected_gems(.5,n) for n in (1,2,3)],
                bridgeCanReturn=[timed_return(2,t) for t in (1.9,2,2.1)])
