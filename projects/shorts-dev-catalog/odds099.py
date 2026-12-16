"""Teaching states for an independent ticket booth. No item asset or layout from the game."""
from collections import Counter
from fractions import Fraction
from itertools import product

from rewards099 import BASE, KINDS, choose_better, diamond_count, draw, examples, fish_weights, rates

THEORY=examples()
GEMS=diamond_count(3)
ALL_PAIRS=100*100
VIEWS=(None,1,1,2,2,None,3,3,4,5,5,6,6,7,7,8,8,9,9,10,10,None,11,12,12,13,14,14,15,16,16,17,17,18,18,19,19,20,20,20,21,22,22,None,23,24,24,25,25,26,26,27,28,29,29,30,30,31,None,32,32,33,34,34,35,35,36,36,37,38,39,39,40,40,41,41)
PAGES={i:v for i,v in enumerate(VIEWS,1) if v is not None}
JUNK_ONLY=THEORY['minusJunk']
FIVE=THEORY['extrapolated']


def ticket_table(i):
    """Intermediate bins in the +1 breakdown are labelled working steps only."""
    if i not in PAGES:
        raise ValueError('No ticket simulation on this line')
    if i in (24,25):
        return (84,10 if i==24 else 8,5)
    if i==26:
        return fish_weights(1)
    if 27<=i<=33 or i in (35,41):
        return fish_weights(3)
    if 37<=i<=40:
        return JUNK_ONLY
    if 42<=i<=43:
        return FIVE
    return BASE


def labels(weights):
    return tuple(k for k,n in zip(KINDS,weights,strict=True) for _ in range(n))


def draw_pair(a,b):
    return choose_better(draw(BASE,a),draw(BASE,b))


def histogram():
    items=labels(BASE)
    return Counter(choose_better(a,b) for a,b in product(items,repeat=2))


def visible(i):
    weights=ticket_table(i)
    ticket={19:62,20:62,21:94,34:94,35:94,63:94,64:62}.get(i)
    pick=None if ticket is None else draw(weights,ticket)
    return dict(weights=list(weights),total=sum(weights),ticket=ticket or 0,pick=pick or '',
                # Tags used in both native view and explanation. One is the first ticket.
                phase='work' if i in (24,25) else 'test' if 36<=i<=40 or i in (42,43) or 60<=i<=74 else 'game',
                rare=float(100*rates(weights)['treasure']))


def region(i):
    # Each row is the first roll. A column is a second roll with replacement.
    if i in (67,68,69):
        return [(85,85,10,10)]
    if i==70:
        return [(0,95,100,5),(95,0,5,95)]
    if i==71:
        return [(0,95,100,5)]
    if i==72:
        return [(0,95,100,5),(95,0,5,100)]
    if i in (73,74):
        return [(0,95,100,5),(95,0,5,95)]
    raise ValueError('Not a two-roll region')


def proof():
    tallies=histogram()
    assert {k:Fraction(t,ALL_PAIRS) for k,t in tallies.items()}==THEORY['retry']
    return dict(pairs=dict(tallies),quantity=list(GEMS),payout=sum(GEMS),weights=THEORY['weights'],
                totals=THEORY['totals'],examples=[visible(i)for i in [19,21,26,28,34,35,37,43,63,64]])
