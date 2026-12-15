"""A mountain courier prototype. These are demonstration parameters and synthetic cohorts."""
from dataclasses import dataclass
from fractions import Fraction
from random import Random

LANES=range(3)
FLOORS=4
RACKS=10
SLOTS=3
RARE=0

def ticket(rng,options):
    # A single numbered draw, with 60 divisible by 2, 3 and 10.
    number=rng.randrange(60)
    return number,options[number*len(options)//60]

def journey(seed, rewards, separate, *, trace=False):
    # Use explicit seeds. Do not depend on process-dependent string hashes.
    map_roll=Random(seed)
    card_roll=Random(seed+1000) if separate else map_roll
    lane=1
    route=[lane]
    cards=[]
    pulls=[]
    for pickups in rewards:
        picks=[ticket(card_roll,range(RACKS)) for _ in range(pickups)]
        cards.append([card for number,card in picks])
        number,lane=ticket(map_roll,[i for i in LANES if abs(i-lane)<=1])
        pulls.append(([n for n,c in picks],number))
        route.append(lane)
    if trace:return pulls
    return route,cards

def crossings(seed):
    # Draw the open spots. Later checks enforce both branches and paths to the final gate.
    rng=Random(seed)
    while True:
        open_lanes=tuple(tuple(i for i in LANES if rng.randrange(2)) for _ in range(FLOORS))
        yield ((1,),)+open_lanes

def next_to(lane,options):
    return tuple(i for i in options if abs(lane-i)<=1)

def reachable(floors):
    if len(floors)!=FLOORS+1 or floors[0]!=(1,):
        raise ValueError('Need one depot and four floors')
    valid={(FLOORS,j) for j in floors[-1]}
    for index in reversed(range(FLOORS)):
        for lane in floors[index]:
            if any((index+1,k) in valid for k in next_to(lane,floors[index+1])):
                valid.add((index,lane))
    return valid

def map_ok(floors):
    safe=reachable(floors)
    return len(floors[1])==2 and all((1,i) in safe for i in floors[1])

def choose_map(seed,limit=16):
    stages=[]
    rng=crossings(seed)
    for _ in range(limit):
        attempt=next(rng)
        stages.append(attempt)
        if map_ok(attempt):return stages
    raise ValueError('No map satisfying both branches within the limit')

def offer_stream(seed,num):
    rng=Random(seed)
    for _ in range(num):
        yield tuple(rng.randrange(RACKS) for _ in range(SLOTS))

def trial_counts(seed,num):
    rare_slots=offers=0
    for cards in offer_stream(seed,num):
        rare_slots+=cards.count(RARE)
        offers+=RARE in cards
    return rare_slots,offers

def chance():
    return 1-Fraction(RACKS-1,RACKS)**SLOTS

def load(cart,stamp):
    # Courier gets two tickets per crate, or three with the express stamp.
    count=2+int(cart)*2
    each=2+int(stamp)
    return count,each,count*each

@dataclass(frozen=True)
class Hand:
    fuel: int
    card: str
    tickets: int

def play(state,refund):
    if state.fuel<0 or (state.fuel==0 and state.card=='ride'):return None
    if state.card=='ride':return Hand(state.fuel-1,'rest',state.tickets+1)
    if state.card=='rest':return Hand(state.fuel+refund,'ride',state.tickets)
    raise ValueError('Unknown card')

def trace(refund,limit=6):
    if refund not in (0,1):raise ValueError('Invalid refund')
    state=Hand(1,'ride',0)
    steps=[]
    seen={}
    for _ in range(limit):
        # Rest is free. At zero fuel it can still be played.
        key=state.card,state.fuel
        if key in seen:
            earlier=seen[key]
            return steps+[state], earlier, state.tickets-steps[earlier].tickets
        seen[key]=len(steps)
        steps.append(state)
        state=play(state,refund)
        if state is None:return steps,None,0
    raise ValueError('Unresolved within step limit')

def rates():
    # Equal performance within each skill bracket. Selection differs by skill.
    # rows = (won with card, games with, won without, games without)
    data=((2,10,18,90),(72,90,8,10))
    return data

def next_run(delivered):
    return dict(position=0,hand=(),stamps=int(delivered),available=('cart','stamp') if delivered else ('cart',))
