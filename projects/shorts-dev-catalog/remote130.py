"""A 60 Hz tabletop game. Tap a moving luminous tile to earn a stamp.

Only position samples cross the simulated link. The display runs locally.
One common clock, exact integer one-way delays and an orthographic view make
every timestamp observable. This is an example policy, not a game protocol.
Coordinates are metres. Tick 0 is the start of the recording.
"""
from fractions import Fraction
from math import isfinite

HZ = 60
LAST = 60
INTERVAL = 3      # one position sample per three server updates
DOWN = 3
BUFFER = 3        # render DOWN + BUFFER ticks behind the server clock
UP = 3
HISTORY = 12      # inclusive maximum age, so 13 stored states
PRESS = 31
TURN = 25         # the tile crosses the origin here, or reverses in the variant
WIDTH = .60
SPEED = 6
CURTAIN = .50     # masks every point x >= CURTAIN when enabled
LATE = 27         # optional extra delay for this one sample
EXTRA = 5


def _tick(t):
    if type(t)!=int or not 0<=t<=LAST:
        raise ValueError('Expected a recording tick in 0..60')


def _position(tick,turn):
    delta = tick-TURN
    if turn:
        delta = -abs(delta)
    return Fraction(SPEED*delta,HZ)


def position(tick,*,turn=False):
    """True tile centre. A rightward run and an optional abrupt reversal."""
    _tick(tick)
    return float(_position(tick,turn))


def arrival(stamp,*,late=False):
    _tick(stamp)
    if stamp%INTERVAL:
        raise ValueError('No sample sent at this tick')
    return stamp+DOWN+(EXTRA if late and stamp==LATE else 0)


def _display(tick,turn,late):
    # With reordered deliveries use the newest source time, not last arrival.
    available = [s for s in range(0,tick+1,INTERVAL) if arrival(s,late=late)<=tick]
    latest = available[-1] if available else None
    requested = tick-DOWN-BUFFER
    left = max((s for s in available if s<=requested),default=None)
    right = min((s for s in available if s>=requested),default=None)
    if left is None:
        return latest,requested,None,None,None,None,None
    # If the next sample has not arrived, hold the last available position.
    # Do not label a held frame with a timestamp it could not reconstruct.
    shown = requested if right is not None else left
    mix = Fraction(0) if right is None or right==left else Fraction(shown-left,right-left)
    x = _position(left,turn)
    if mix:
        x += mix*(_position(right,turn)-x)
    return latest,requested,left,right,mix,shown,x


def frame(tick,*,turn=False,late=False):
    """Replay one tick. Null display values mean the buffer is filling."""
    _tick(tick)
    latest,wanted,a,b,mix,shown,x = _display(tick,turn,late)
    return dict(tick=tick,serverX=position(tick,turn=turn),
                latestTick=latest,latestX=None if latest is None else position(latest,turn=turn),
                wantedTick=wanted,fromTick=a,toTick=b,mix=None if mix is None else float(mix),
                displayTick=shown,displayX=None if x is None else float(x),
                held=shown is not None and shown!=wanted)


def _judge(tick,centre,tap,cover):
    half = Fraction(str(WIDTH))/2
    edge = Fraction(str(CURTAIN))
    inside = abs(tap-centre)<=half
    masked = cover and tap>=edge
    return dict(tick=tick,x=float(centre),offset=float(abs(tap-centre)),
                inside=inside,maskAtTap=masked,fullyHidden=cover and centre-half>=edge,
                hit=inside and not masked)


def trial(press=PRESS,*,tap=None,turn=False,late=False,cover=False,up=UP,history=HISTORY):
    """Compare three independent rulings on exactly the same point.

    This toy server knows the playback schedule. It uses the actual displayed
    time, even on a hold. Only authoritative history is eligible for scoring.
    No old request is silently clamped onto a different tick.
    """
    _tick(press)
    if type(up)!=int or up<0 or type(history)!=int or history<0:
        raise ValueError('Use nonnegative integer delays and history ages')
    receive = press+up
    _tick(receive)
    *_,shown,x = _display(press,turn,late)
    if shown is None:
        raise ValueError('The display buffer is still filling')
    if tap is not None and (type(tap) not in (int,float) or not isfinite(tap)):
        raise ValueError('Expected a finite coordinate')
    aim = x if tap is None else Fraction(str(tap))
    # Retain only a bounded immutable window of the server simulation.
    first = max(0,receive-history)
    states = tuple(_position(k,turn) for k in range(first,receive+1))
    before = states[-1]
    old = None if shown<first else _judge(shown,states[shown-first],aim,cover)
    return dict(pressTick=press,receiveTick=receive,displayTick=shown,
                displayAge=press-shown,rewindAge=receive-shown,oldestTick=first,
                tapX=float(aim),screen=_judge(shown,x,aim,cover),
                atPress=_judge(press,_position(press,turn),aim,cover),
                atReceipt=_judge(receive,before,aim,cover),
                rewind=old,expired=old is None,awarded=old is not None and old['hit'],
                liveBeforeX=float(before),liveAfterX=float(states[-1]))


def movement(start=30,steps=12,*,late=False):
    """Measure both presentations over the same number of tick transitions."""
    _tick(start)
    if type(steps)!=int or steps<1 or start<DOWN+BUFFER:
        raise ValueError('Expected a nonempty interval after warm-up')
    _tick(start+steps)
    rows = [frame(t,late=late) for t in range(start,start+steps+1)]
    def stats(field):
        values = [r[field] for r in rows]
        shifts = [round(b-a,9) for a,b in zip(values,values[1:])]
        return dict(increments=shifts,stationary=shifts.count(0),
                    maxStep=max(map(abs,shifts)),distance=round(sum(map(abs,shifts)),9))
    return dict(start=start,end=start+steps,steps=steps,
                latest=stats('latestX'),buffered=stats('displayX'))


def report():
    main = trial(cover=True)
    hidden = next(k for k in range(LAST+1) if _position(k,False)-Fraction(str(WIDTH))/2
                  >=Fraction(str(CURTAIN)))
    return dict(hz=HZ,lastTick=LAST,speed=SPEED,width=WIDTH,curtainX=CURTAIN,
                sendEvery=INTERVAL,samplesPerSecond=HZ//INTERVAL,down=DOWN,buffer=BUFFER,
                up=UP,history=HISTORY,pressFrame=frame(PRESS),movement=movement(),
                main=main,firstFullyHidden=hidden,
                centreShiftWidths=round(main['atReceipt']['offset']/WIDTH,9),
                turnFrame=frame(PRESS,turn=True),turnEdge=trial(turn=True,tap=-.40),
                lateFrame=frame(PRESS,late=True),late=trial(late=True),
                expired=trial(up=7),measuredNetwork=False,gameInternals=False,
                assumptions=['One shared 60 Hz clock, positions in metres, no prediction.',
                             'Fixed cover, inclusive tile edge, instantaneous point tap.',
                             'The server reads the recorded pose without moving the live tile.'])


if __name__=='__main__':
    import json
    print(json.dumps(report(),indent=2,allow_nan=False))
