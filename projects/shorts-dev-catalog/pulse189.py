"""Episode 189. Original repair-drone bench at 60 Hz, dimensions in metres.

One hit at tick zero. A low roof protects the start pad from overhead sparks,
with a clear horizontal path to the faulty switch. An electrical command is
instantaneous. We compare scripts, not human behaviour or actual game values.
"""
from typing import NamedTuple

HZ,END=60,120
CAP,LOSS=5,2
UNIT=20  # path samples per metre
PAD=10   # centre within 0.50 m of start, inclusive
REACH=60
SWITCH=70
RADII=(.25,.25)
WINDOW=60
RULES=('none','shelter','trigger','touch','counter')
FIELDS=('steady','spark','shrink')


class Route(NamedTuple):
    start:int
    steps:int
    command:int|None


# Translating one sample per tick gives 3 m/s. All stops respect both radii.
PLANS={'hide':Route(0,0,None),'remote':Route(0,0,60),
       'advance':Route(0,60,60),'short':Route(0,59,60),
       'late':Route(0,60,61),'delay':Route(45,60,105),
       'walk':Route(0,60,None)}
ROUTES=tuple(PLANS)


def path(route,tick):
    if route not in ROUTES or type(tick)!=int or not 0<=tick<=END:
        raise ValueError('Expected a path and integer tick 0..120')
    p=PLANS[route]
    u=max(0,min(p.steps,tick-p.start))
    return dict(x=u/UNIT,covered=u<=PAD,moving=p.start<tick<=p.start+p.steps,
                distance=(SWITCH-u)/UNIT,gap=(REACH-u)/UNIT,
                command=p.command==tick,off=p.command is not None and tick>=p.command,
                exposedTicks=max(0,tick-p.start-PAD) if p.steps>PAD else 0)


def field(route,tick,kind):
    """Separate interventions. The roof stops the spark, not the area penalty."""
    if kind not in FIELDS:
        raise ValueError('Unknown field')
    p=path(route,tick)
    # Centre at the contact position. Radius 4 until tick 60, then 1 at 120.
    radius=(80-max(0,tick-60))/UNIT if kind=='shrink' else None
    inside=radius is None or p['gap']<=radius
    pulse=(kind=='spark' and tick==45) or (kind=='shrink' and tick==120)
    loss=int(pulse and (not p['covered'] if kind=='spark' else not inside))
    return dict(kind=kind,radius=radius,inside=inside,pulse=pulse,loss=loss)


def award(route,rule):
    """One recovery opportunity. The timing rule responds to the initial
    impact only. Touch is tested when the switch first turns off.
    """
    if route not in ROUTES or rule not in RULES:
        raise ValueError('Unknown intervention')
    p=PLANS[route]
    if rule=='shelter':
        # Every path is monotone, so membership at 60 also proves continuous cover.
        return HZ if path(route,HZ)['covered'] else None
    k=p.command
    if k is not None:
        if rule=='trigger' or (rule=='touch' and path(route,k)['gap']==0):
            return k
        if rule=='counter' and 0<k<=WINDOW:
            return k
    return None


def frame(route,rule,tick,pressure='steady'):
    p=path(route,tick)
    env=field(route,tick,pressure)
    gained=award(route,rule)
    paid=gained is not None and tick>=gained
    healed=LOSS if paid else 0
    # One possible independent one-point penalty, never a second opening hit.
    lost=sum(field(route,t,pressure)['loss'] for t in (45,120) if t<=tick)
    hp=CAP-LOSS+healed-lost
    events=[]
    if tick==0:
        events.append('impact')
    if env['pulse']:
        events.append('pulse')
    if env['loss']:
        events.append('damage')
    if p['command']:
        events.append('disable')
    if tick==gained:
        events.append('recover')
    return dict(route=route,rule=rule,tick=tick,seconds=tick/HZ,**p,field=env,
                hp=hp,healed=healed,penalty=lost,events=events,
                source=[p['x'],.6,0.],switch=[SWITCH/UNIT,.6,0.],
                remaining=max(0,WINDOW-tick),windowOpen=0<tick<=WINDOW,
                beam=tick-PLANS[route].command if p['off'] else None,
                rewardAge=tick-gained if paid else None)


def shortest(rule,pressure='steady'):
    """Which scripted paths finish full with the least travel? Report ties.
    This is just a finite objective, not an estimate of player preferences.
    """
    finals=[frame(c,rule,END,pressure) for c in ROUTES]
    full=[p for p in finals if p['hp']==CAP]
    if not full:
        return dict(metres=None,routes=[])
    d=min(p['x'] for p in full)
    return dict(metres=d,routes=[p['route'] for p in full if p['x']==d])


def report():
    def hp(route,rule,pressure='steady'):
        return frame(route,rule,END,pressure)['hp']
    routes=['hide','remote','short','advance','late','delay','walk']
    rules=list(RULES)
    outside=[t for t in range(END+1) if not field('hide',t,'shrink')['inside']]
    return dict(hz=HZ,end=END,cap=CAP,start=CAP-LOSS,window=WINDOW,
                routes=routes,rules=rules,commands=[PLANS[c].command for c in routes],
                metres=[path(c,END)['x'] for c in routes],
                finalHp={r:[hp(c,r) for c in routes] for r in rules},
                fullAtShortest={r:shortest(r) for r in rules},
                exposedTicks={c:path(c,END)['exposedTicks'] for c in ('hide','advance')},
                shortGap=path('short',60)['gap'],sparkTick=45,
                sparkTouch={c:hp(c,'touch','spark') for c in ('advance','delay')},
                shrink=dict(firstOutside=outside[0],pulse=120,
                            finalHp={c:hp(c,'none','shrink') for c in ('hide','walk')}),
                humanChoiceMeasured=False)
