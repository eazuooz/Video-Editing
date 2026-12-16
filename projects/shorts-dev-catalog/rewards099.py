"""099. Separate a drop-table change, a quantity change and an independent retry."""
from fractions import Fraction
from itertools import accumulate, product
from bisect import bisect_right

# Fixed display order on the demonstration track, not an RNG seed or a prediction.
KINDS=('fish','junk','treasure')
RANK={'junk':0,'fish':1,'treasure':2}
BASE=(85,10,5)
QUALITY=(-1,-2,2)


def level_check(level):
    if type(level) is not int or not 0<=level<=3:
        raise ValueError('Normal enchantments have levels I to III, or 0 when absent')


def fish_weights(level,*,open_water=True):
    """Java 1.21.4 example without any other luck bonus."""
    level_check(level)
    fish,junk,rare=(w+level*q for w,q in zip(BASE,QUALITY,strict=True))
    return fish,junk,rare if open_water else 0


def rates(weights):
    if len(weights)!=3 or not sum(weights) or any(type(x) is not int or x<0 for x in weights):
        raise ValueError('Need nonnegative integer slots with at least one outcome')
    return {k:Fraction(w,sum(weights)) for k,w in zip(KINDS,weights,strict=True)}


def draw(weights,ticket):
    """Tickets on screen start at one. Empty bins never win."""
    rates(weights)
    if type(ticket) is not int or not 1<=ticket<=sum(weights):
        raise ValueError('No such ticket in this draw')
    return KINDS[bisect_right(tuple(accumulate(weights)),ticket-1)]


def diamond_count(level):
    level_check(level)
    return tuple(max(1,t) for t in range(level+2))


def choose_better(first,second):
    return max((first,second),key=RANK.__getitem__)


def retry_table(weights):
    odds=rates(weights)
    result=dict.fromkeys(KINDS,Fraction(0))
    for a,b in product(KINDS,repeat=2):
        result[choose_better(a,b)]+=odds[a]*odds[b]
    return result


def examples():
    actual=[fish_weights(i) for i in range(4)]
    bonus=diamond_count(3)
    return dict(
        weights=actual,totals=list(map(sum,actual)),
        # Neither house rule purports to be a normal level-five enchantment.
        minusJunk=(85,0,5),extrapolated=(80,0,15),
        quantity=bonus,average=Fraction(sum(bonus),len(bonus)),retry=retry_table(BASE))
