"""The catching drill runs on integer 60 Hz ticks. It describes our model only."""
from dataclasses import dataclass
from math import hypot, isfinite

RATE = 60
PRESS = 10
WIDTH = 8
READY = 20
LINE = .35
RADIUS = .105
Y = (1.13, 1.32, 1.51)
GRAVITY = 9.81
SPEED = 4.8

@dataclass(frozen=True)
class Flight:
    arrival: int = 16
    lane: int = 2
    lift: float = 0.

    def __post_init__(self):
        if type(self.arrival) is not int or not 12 <= self.arrival <= 24:
            raise ValueError('Unsupported arrival')
        if type(self.lane) is not int or self.lane not in range(3):
            raise ValueError('Unknown arrival height')
        if not isfinite(self.lift) or abs(self.lift) > .08:
            raise ValueError('Outside the training court')

    def state(self, tick):
        t = (tick-self.arrival)/RATE
        # The hands meet the ball near the apex of its arc.
        return LINE-SPEED*t, Y[self.lane]+self.lift-.5*GRAVITY*t*t, -SPEED, -GRAVITY*t

    def predict(self, tick):
        # Use only the current sample. Solve x = LINE for constant x velocity.
        x, y, vx, vy = self.state(tick)
        delay = (LINE-x)/vx
        if delay < 0:
            raise ValueError('Already crossed the line')
        return tick+delay*RATE, y+vy*delay-.5*GRAVITY*delay**2

def allowed(tick, start=PRESS):
    if type(start) is not int or type(tick) is not int:
        raise TypeError('Whole ticks only')
    return start <= tick < start+WIDTH

def ease(t):
    t = min(1,max(0,t))
    return t*t*(3-2*t)

def candidate(y):
    if not isfinite(y):
        raise ValueError('Missing observation')
    return min(range(len(Y)), key=lambda k: abs(Y[k]-y))

def hands(tick, ball, mode):
    """Wrist target in the figure's side plane, blend weight, and state."""
    arrival, y = ball.predict(PRESS)
    lane = candidate(y)
    rest = (.108, 1.032)
    goal = (.245, Y[lane]-.043)
    if mode not in {'panel','wait','snap','mid','blend'}:
        raise ValueError(mode)
    opening = READY if mode=='wait' else PRESS
    caught = allowed(round(arrival),opening)
    if mode=='mid':
        goal = (.245,Y[1]-.043)
    if mode=='snap':
        weight = float(tick>=PRESS)
    elif mode in ('wait','panel'):
        weight = ease((tick-PRESS)/(READY-PRESS))
    else:
        weight = ease((tick-PRESS)/(arrival-PRESS))
    # A late ball passes the guide. Don't attach it when the window has closed.
    if mode=='blend' and not caught:
        weight *= 1-ease((tick-PRESS-3)/4)
    pull = .072*ease((tick-arrival)/6) if mode in ('blend','snap') and caught else 0.
    x=rest[0]+(goal[0]-rest[0])*weight-pull
    y=rest[1]+(goal[1]-rest[1])*weight-pull*.5
    return x,y,weight,opening,caught

def sample(tick, ball=Flight(), mode='blend'):
    if type(tick) is not int or not 0 <= tick <= 32:
        raise ValueError(tick)
    u,w,weight,start,caught=hands(tick,ball,mode)
    bx,by,_,_=ball.state(tick)
    linked=mode in ('blend','snap') and caught and tick>=ball.arrival
    if linked:
        bx,by=u+RADIUS,w+.043+ball.lift
    status='waiting' if tick<ball.arrival else 'got' if caught else 'late' if ball.arrival>=start+WIDTH else 'early'
    return dict(tick=tick,opening=start,closing=start+WIDTH-1,live=allowed(tick,start),
        status=status,ball=[bx,by],wrist=[u,w],linked=linked,weight=weight,
        pose=candidate(ball.predict(PRESS)[1]) if tick>=PRESS else -1,
        gap=hypot(bx-u-RADIUS,by-w-.043))
