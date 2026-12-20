"""Silent, deterministic desktop experiment. The pointer is a table of virtual offsets."""
from functools import lru_cache
import pet177 as model


VIEWS={i:i//3 for i in range(3,57)}
WIDE=(1,2,5,18)
TWINS=(14,15,16)
SWITCH=(9,11,14,15,17,21,23,25)
# Inclusive source times. Absolute time is held while we inspect a pixel.
TRAVEL={3:(0,24),4:(24,42),5:(42,60),6:(0,30),7:(30,75),8:(75,100),
        15:(60,60),16:(60,100),26:(84,116),
        27:(68,68),28:(68,71),29:(71,72),30:(72,78),31:(78,84),32:(84,96),
        33:(0,0),34:(0,6),35:(6,30),36:(30,42),37:(42,54),38:(0,54),
        39:(72,78),40:(78,84),41:(84,86),42:(72,76),43:(76,78),44:(78,83),
        45:(72,83),46:(83,84),47:(84,97),48:(72,84),49:(84,96),50:(96,96),
        51:(71,82),52:(82,84),53:(84,87),54:(0,48),55:(48,87),56:(87,120)}
KEYS=tuple((i,60) for i in VIEWS)+tuple((i,29) for i in SWITCH)+(
    (5,20),(16,0),(26,30),(30,0),(32,55),(38,20),(43,30),(49,0),(55,25))


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Expected a sprout cue and an integer phase 0..60')
    v=VIEWS[i]
    a,b=TRAVEL.get(i,(100,100))
    t=a+((b-a)*tick+30)//60
    switched=tick>=30
    case='through'
    if v==1:
        case='embedded'
    elif i<=8 or i==9 and not switched:
        case='panel'
    elif i<=10 or i==11 and not switched:
        case='bare'
    elif i<=20 or i==21 and not switched:
        case='clear'
        if i==14 and switched:
            case='half'
        if i==15 and switched or i==16 or i==17 and not switched:
            case='behind'
    elif i<=24 or i==25 and not switched:
        case='shape'
    point='none'
    if 18<=i<=25:
        point='empty' if i<23 or i==23 and not switched else 'center'
    elif i==26:
        point='fixed'
    elif 9<=v<=17:
        point='cursor'
    return dict(id=i,view=v,tick=tick,clock=t,kind=case,point=point)


def poses():
    rows=[]
    for i in VIEWS:
        ticks={0,30,60}
        if i in SWITCH:
            ticks.update((29,31))
        a,b=TRAVEL.get(i,(100,100))
        if b>a:
            ticks.update((15,45))
        if i in (5,7,16,26,35,38,54,55,56):
            ticks.update((5,10,20,25,35,40,50,55))
        if 42<=i<=50 or i in (30,31,32):
            for t in range(a,b+1):
                ticks.add(round(60*(t-a)/(b-a)) if b>a else 0)
        rows.extend(pose(i,t) for t in sorted(ticks))
    return rows


@lru_cache(None)
def changes(t):
    states=[model.response(j) for j in range(72,t+1)]
    return tuple(sum(a[k]!=b[k] for a,b in zip(states,states[1:])) for k in ('raw','gaze'))


def lenses(row):
    # Sprite-centre x,y in the 1080 square, and pixels per logical unit.
    if row['view'] in WIDE or row['id']==26:
        return [(180.5+row['clock']*6,532.5,2)]
    if row['view'] in TWINS:
        return [(282.5,540.5,6),(797.5,540.5,6)]
    return [(381.5 if 9<=row['view']<=17 else 540.5,530.5,7)]


@lru_cache(None)
def scene(kind,t):
    return model.frame(kind,t)


def expected(row):
    if row!=pose(row['id'],row['tick']):
        raise ValueError('Unknown desktop pose')
    f=scene(row['kind'],row['clock'])
    state=f['state']
    view=row['view']
    cameras=lenses(row)
    pupils=[]
    for j,(cx,cy,scale) in enumerate(cameras):
        dx,dy=state['raw' if view in TWINS and not j else 'gaze']
        for side in (-1,1):
            pupils.extend([cx+scale*(10*side+3*dx),cy+scale*(-8+3*dy)])
    point=row['point']
    target='none' if point=='none' else f['probes'][point]['target']
    probe=[] if point=='none' else f['probes'][point]['point']
    return dict(f=f,pupils=pupils,counts=list(changes(row['clock'])),target=target,
                probe=probe,cameras=[v for l in cameras for v in l])


@lru_cache(None)
def pointer_path(clock):
    return tuple(v for j in range(clock+1) for v in model.response(j)['offset'])


def payload(row,first=False):
    e=expected(row)
    f=e['f']
    return dict(pose=row,ellipses=[v for dot in f['ellipses'] for v in dot],
                cameras=e['cameras'],offset=f['state']['offset'],
                path=list(pointer_path(row['clock'])))
