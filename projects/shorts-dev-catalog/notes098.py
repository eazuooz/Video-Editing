"""Cue the same struck key in controlled conditions after, never under, speech."""
from dataclasses import dataclass,asdict
from math import cos,pi,sin
import numpy as np

from portal098 import approach,path
from tone098 import play,key,PER_FRAME

C4=261.6256


@dataclass(frozen=True)
class Strike:
    mode:str
    u:float=0.
    hz:float=C4
    frames:int=46


# The pair after line 21 and the final replay each share a camera and source.
direct=Strike('direct')
quiet=Strike('quiet')
muffled=Strike('muffled')
via=Strike('door')
inside=Strike('door',1.)
DEMO={
    3:[via],
    8:[direct],11:[direct],15:[quiet],18:[muffled],21:[quiet,muffled],
    29:[Strike('direct',hz=C4/2)],32:[Strike('direct',hz=4*C4)],
    48:[Strike('turn')],53:[Strike('distance')],57:[via],
    60:[Strike('door',.22)],61:[Strike('door',.40)],62:[Strike('door',.51)],
    63:[Strike('door',.85)],66:[inside],
    69:[via,inside],
}


def tail(i):
    notes=DEMO.get(i,[])
    if not notes:
        return 0
    return 7+sum(s.frames+9 for s in notes)


def events(c):
    i=c['id']
    if i not in DEMO:
        return []
    if not c['shot'].startswith('D'):
        raise ValueError('The original footage must stay silent')
    offset=c['count']-tail(i)+7
    if (offset-7-c['lead'])*400 < c['samples']:
        raise ValueError('The voice and test sound would overlap')
    rows=[]
    for s in DEMO[i]:
        rows.append(dict(**asdict(s),cue=i,start=c['start']+offset,offset=offset))
        offset+=s.frames+9
    assert offset==c['count']
    return rows


def note(r):
    mode,u,hz,n=(r[k] for k in ('mode','u','hz','frames'))
    if mode in ('turn','distance'):
        route=path(approach(u))
        gain=route.level if mode=='distance' else 1.
        a=(1+route.pan)*pi/4
        lr=np.asarray([cos(a),sin(a)])*gain
        return (key(hz,n)[:,None]*lr).astype(np.float32)
    return play(mode,hz,n,u)


def audition(cues):
    # Build only the stereo effects bus. Master level and music are checked separately.
    end=0
    rows=[]
    for c in cues:
        if c['start']!=end or not c['count']>0:
            raise ValueError('Expected consecutive cues')
        rows.extend(events(c))
        end+=c['count']
    fx=np.zeros((end*PER_FRAME,2),np.float32)
    music=np.ones(end*PER_FRAME,np.float32)
    for r in rows:
        a=r['start']*PER_FRAME
        b=a+r['frames']*PER_FRAME
        dry=note(r)
        assert len(dry)==b-a and not np.any(fx[a:b])
        fx[a:b]=dry
        # Leave a quiet bed. Equal-power panning and identical gain between A and B.
        fade=6*PER_FRAME
        ramp=np.linspace(0,1,fade,dtype=np.float32)
        vol=1.-.88*ramp*ramp*(3.-2.*ramp)
        music[a-fade:a]=np.minimum(music[a-fade:a],vol)
        music[a:b]=.12
        music[b:b+fade]=np.minimum(music[b:b+fade],vol[::-1])
    return fx,music,rows
