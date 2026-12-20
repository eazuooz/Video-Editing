"""A closed, synthetic desktop in logical pixels. No window system or input APIs.

Pixel centres have integer coordinates, +x right and +y down. Rectangles are
half-open. One moving sprout is either clipped to its host or composited as a
separate layer. Drawing order, opacity and the hit rule are independent here.
All notifications and pointer coordinates are constants of this experiment.
"""
from collections import Counter
from functools import lru_cache
from math import pi, sin

HZ,END=60,120
WIDTH,HEIGHT=480,270
GAME=(24,44,204,234)
WORK=(276,66,456,234)
DESK=(0,0,WIDTH,HEIGHT)
PANES={'desk':DESK,'game':GAME,'work':WORK}
PAINT={'desk':0x132c40,'game':0x2a8e7c,'work':0x2854a0,'panel':0x8993ab,'rim':0xffedcc}
GOLD=0xf4ac40
NOTICES=(72,78,84)
REST=12
ENTER,EXIT,PLAIN=22,14,18
# Placement, window frame, opaque background, character opacity and hit policy.
CASES={
    'embedded': ('game',False,False,1.,'pass'),
    'panel':    ('front',True,True,1.,'rect'),
    'bare':     ('front',False,True,1.,'rect'),
    'clear':    ('front',False,False,1.,'rect'),
    'half':     ('front',False,False,.5,'rect'),
    'behind':   ('back',False,False,1.,'rect'),
    'shape':    ('front',False,False,1.,'shape'),
    'through':  ('front',False,False,1.,'pass'),
}


def _tick(t):
    if type(t)!=int or not 0<=t<=END:
        raise ValueError('Expected an integer tick from 0 to 120')


def _inside(rect,x,y):
    l,t,r,b=rect
    return l<=x<r and t<=y<b


def _rgb(n):
    return [(n>>k)&255 for k in (16,8,0)]


def _axis(d,previous):
    if d>=ENTER:
        return 1
    if d<=-ENTER:
        return -1
    if previous*d>EXIT:
        return previous
    return 0


def _offset(t):
    # Eight compass stops around the centre. Then a ±1 px boundary oscillation,
    # one deliberate crossing, the same oscillation again, and a return to rest.
    stops=((0,0),(-30,0),(-30,-30),(0,-30),(30,-30),(30,0),
           (30,30),(0,30),(-30,30),(0,0))
    if t<54:
        k,j=divmod(t,6)
        return tuple(a+(b-a)*j//6 for a,b in zip(stops[k],stops[k+1]))
    if 72<=t<=96:
        return (24 if t==84 else 17+2*(t%2),0)
    return (0,0)


def response(tick):
    """Two independent toy notification channels, sampled from tick zero on every seek."""
    _tick(tick)
    stable=(0,0)
    for t in range(tick+1):
        delta=_offset(t)
        stable=tuple(_axis(d,a) for d,a in zip(delta,stable))
    plain=[int(d>=PLAIN)-int(d<=-PLAIN) for d in delta]
    count=sum(tick>=t for t in NOTICES)
    age=tick-NOTICES[count-1] if count else -1
    gesture='rest' if age<0 or age>=REST else 'left' if count%2 else 'right'
    return dict(offset=list(delta),raw=plain,gaze=list(stable),notice=tick in NOTICES,
                gesture=gesture,age=age)


def _foot(tick,sign):
    # Six ticks planted, six in flight. The local stance speed cancels +3 px/tick.
    phase=(tick+(6 if sign>0 else 0))%12
    travel=9-3*phase if phase<=6 else -9+3*(phase-6)
    rise=0 if phase<=6 else round(7*sin(pi*(phase-6)/6))
    return [16*sign+travel,30-rise]


def _art(tick,state):
    """Back-to-front local ellipses [cx,cy,rx,ry,RGB24]. Opacity is applied once after union."""
    dark=0x193240
    dots=[]
    for sign in (-1,1):
        x,y=_foot(tick,sign)
        dots.extend([[x,y-5,4,8,dark],[x,y,6,4,0x70442c]])
        raised=state['gesture']==('left' if sign<0 else 'right')
        dots.append([sign*27,-7 if raised else 6,7,10,0x86dc72])
    dots.extend([[0,-24,3,9,0x216953],[-9,-32,10,5,0x61cb83],[8,-35,9,5,0xb2e96d],
                 [0,1,26,25,dark],[0,0,24,23,GOLD],[0,13,15,7,0xffda83],
                 [0,7,4,2,dark]])
    dx,dy=state['gaze']
    for sign in (-1,1):
        dots.extend([[sign*10,-8,7,7,0xfff7dd],[sign*10+dx*3,-8+dy*3,3,3,dark]])
    return dots


@lru_cache(256)
def _ink(shapes):
    ink={}
    for cx,cy,a,b,rgb in shapes:
        for x in range(-a,a+1):
            for y in range(-b,b+1):
                if (x*b)**2+(y*a)**2<=(a*b)**2:
                    ink[x+cx,y+cy]=rgb
    # All glyph rows fall inside both opaque panes' vertical spans throughout this walk.
    columns=Counter(x for x,y in ink)
    assert all(-44<=x<44 and -44<=y<44 and
               all(r[1]<=144+y<r[3] for r in (GAME,WORK)) for x,y in ink)
    return ink,columns


def _scene(case,tick):
    _tick(tick)
    if case not in CASES:
        raise ValueError('Unknown desktop experiment')
    layer,frame,matte,alpha,rule=CASES[case]
    order=['desk','game','work']
    if layer!='game':
        order.insert(1 if layer=='back' else 3,'pet')
    cx,cy=60+3*tick,144
    state=response(tick)
    rect=[cx-44,cy-44,cx+44,cy+44]
    return dict(case=case,tick=tick,center=[cx,cy],window=None if layer=='game' else rect,
                order=order,rim=frame,matte=matte,opacity=alpha,rule=rule,
                pointer=[cx+state['offset'][0],cy+state['offset'][1]],state=state,
                ellipses=_art(tick,state))


def _layers(scene,x,y):
    below=next(k for k in ('work','game','desk') if _inside(PANES[k],x,y))
    order=scene['order']
    rect=scene['window']
    eligible=below=='game' if rect is None else _inside(rect,x,y)
    exposed=eligible and (rect is None or order.index('pet')>order.index(below))
    return below,eligible,exposed


def _site(scene,ink,x,y):
    if type(x)!=int or type(y)!=int or not _inside(DESK,x,y):
        raise ValueError('Expected an integer pixel on the desktop')
    cx,cy=scene['center']
    dx,dy=x-cx,y-cy
    glyph=ink.get((dx,dy))
    below,eligible,exposed=_layers(scene,x,y)
    paint=None
    alpha=0.
    if eligible:
        if glyph is not None:
            paint,alpha=glyph,scene['opacity']
        elif scene['rim'] and not _inside((-41,-41,41,41),dx,dy):
            paint,alpha=PAINT['rim'],1.
        elif scene['matte']:
            paint,alpha=PAINT['panel'],1.
    # One source-over operation on an opaque base, in illustrative display-channel units.
    a=alpha if exposed else 0.
    color=[int(a*f+(1-a)*b+.5) for f,b in zip(_rgb(paint or 0),_rgb(PAINT[below]))]
    accepts=scene['rule']=='rect' or scene['rule']=='shape' and glyph is not None
    target='pet' if exposed and accepts else below
    return dict(point=[x,y],below=below,alpha=alpha,effective=a,rgb=color,
                petVisible=bool(a and glyph is not None),target=target)


def sample(case,tick,x,y):
    """Hypothetical click and pixel at the requested point. Sends no input."""
    scene=_scene(case,tick)
    ink,_=_ink(tuple(map(tuple,scene['ellipses'])))
    return _site(scene,ink,x,y)


def frame(case,tick):
    """JSON-ready geometry, toy cursor, visibility and independent hit tests at 60 Hz."""
    scene=_scene(case,tick)
    ink,columns=_ink(tuple(map(tuple,scene['ellipses'])))
    cx,cy=scene['center']
    visible=sum(n for dx,n in columns.items() if _layers(scene,cx+dx,cy)[2])
    probes={'center':(cx,cy),'empty':(cx+35,cy-33),'rim':(cx+43,cy),
            'cursor':scene['pointer'],'fixed':(360,144)}
    scene.update(pixels=len(ink),visible=visible,
                 probes={k:_site(scene,ink,x,y) for k,(x,y) in probes.items()})
    return scene


def report():
    t=100
    points={}
    for case in CASES:
        f=frame(case,t)
        points[case]={k:f['probes'][k] for k in ('center','empty','rim')}
    steps=[]
    for tick in (0,48,60,72,100,120):
        base=frame('clear',tick)
        steps.append(dict(tick=tick,x=base['center'][0],pixels=base['pixels'],
                          visible={k:frame(k,tick)['visible'] for k in ('embedded','behind','clear')}))
    hits={}
    for case in ('clear','shape','through'):
        ticks=[t for t in range(END+1) if sample(case,t,360,144)['target']=='pet']
        hits[case]=dict(first=ticks[0] if ticks else None,last=ticks[-1] if ticks else None,count=len(ticks))
    states=[response(t) for t in range(72,97)]
    changes={k:sum(a[k]!=b[k] for a,b in zip(states,states[1:])) for k in ('raw','gaze')}
    return dict(hz=HZ,end=END,screen=[WIDTH,HEIGHT],game=list(GAME),work=list(WORK),
                perTick=3,steps=steps,compareTick=t,probes=points,notices=list(NOTICES),
                fixedPoint=[360,144],petClicks=hits,
                restAt=NOTICES[-1]+REST,lookDirections=len({tuple(response(t)['gaze']) for t in range(END+1)}),
                jitter=dict(first=72,last=96,enter=ENTER,exit=EXIT,plain=PLAIN,changes=changes),
                scope='Synthetic desktop only. Counts are occupied logical pixels, independent of brightness.')
