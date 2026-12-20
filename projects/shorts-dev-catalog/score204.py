"""Indexed cutouts for an original model theater. No commercial artwork."""
from functools import lru_cache
from math import cos,radians,sin
import band204 as model

CUES=tuple(range(3,57))
VIEWS={i:i//3 for i in CUES}
KEYS=tuple((i,60) for i in CUES)
CLOCKS=((0,11,24,35),(0,11,36,48),(24,29,30,35),
        (24,)*4,(24,)*4,(24,29,30,35),(0,0,11,24),(24,)*4,(24,)*4,
        (0,12,24,48),(24,)*4,(24,)*4,(24,)*4,(24,)*4,
        (24,)*4,(24,)*4,(24,)*4,(29,30,48,72))
SWITCHES=(10,19,28,35,37,39,43,54)
EXTRA={i:(29,31) for i in SWITCHES}
EXTRA.update({4:(1,59),7:(1,15,31,59),8:(56,59),
              13:(10,20,40,50),14:(15,45),
              16:(10,20,40,50),23:(1,15,59),
              30:(59,),31:(59,),32:(29,31,59),45:(15,45),
              46:(6,12,18,24,36,42,48,54),47:(15,45),48:(15,45),
              49:(15,45),52:(15,45),53:(15,45),55:(19,20,59),56:(29,31,59)})


@lru_cache(None)
def pack(case,clock,hat,coat):
    layers=model.frame(case,clock,hat,coat)['layers']
    strips=[[] for _ in layers]
    for d,x,y,w,c in model.runs(layers):
        strips[d].extend((x,y,w,c))
    result=[]
    for r,flat in zip(layers,strips):
        result.extend((1+model.ORDER.index(r['part']),r['index'],r['option'],len(flat)//4,*flat))
    return tuple(result)


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Unknown cue or phase')
    v=VIEWS[i]
    def ramp(a,b):
        return (a*(60-tick)+b*tick+30)//60
    clock=ramp(*CLOCKS[v-1][i%3:i%3+2])
    case={2:'body',3:'swap_hat',6:'swap_coat',7:'held',8:'held',18:'swap_coat'}.get(v,'matched')
    if i==27 or (i==28 and tick<30):
        case='held'
    if (i,tick)>=(35,30) and (i,tick)<(37,30):
        case='back_last'
    if (i,tick)>=(39,30) and (i,tick)<(43,30):
        case='front_first'
    spread=0
    if 12<=i<=17:
        spread=ramp(*(0,20,82,100,100,17,0)[i-12:i-10])
    mark=1 if 24<=i<=29 else 2 if 33<=i<=38 else 3 if 39<=i<=43 else 4 if i==44 else 0
    hat,coat=0,0
    if 12<=i<=20:
        hat=1
    if 7<=v<=14:
        coat=3  # Put a light trim cell at the chest probe.
    if v==15:
        hat=ramp(0,4) if i==45 else 4
        coat=0 if i==45 else ramp(0,9) if i==46 else 9
    elif v==18:
        hat,coat=4,1
    return dict(id=i,view=v,tick=tick,clock=clock,run=model.CASES.index(case),
                spread=spread,mark=mark,hat=hat,coat=coat,art=list(pack(case,clock,hat,coat)))


def poses():
    return [pose(i,t) for i in CUES for t in sorted({0,30,60,*EXTRA.get(i,())})]


def frame(r):
    if r!=pose(r['id'],r['tick']):
        raise ValueError('Unbound drummer')
    return model.frame(model.CASES[r['run']],r['clock'],r['hat'],r['coat'])


def board(r):
    """Cell counts on the right-hand display. Top row of panels is the full redraw."""
    i,t=r['id'],r['tick']
    if i in (45,46,47):
        return 50,0
    if i in (48,49,50):
        return (200*t//60 if i==48 else 200,
                0 if i==48 else 104*t//60 if i==49 else 104)
    if i in (51,52,53):
        return (0 if i==51 else 20*t//60 if i==52 else 20,
                0 if i<53 else 8*t//60)
    return 0,0


def grid(r):
    return (330,18) if 15<=r['view']<=17 else (540,22)


def project(r,d,x,y):
    """Project a grid point through the side turn. d=0 is the rearmost plane."""
    origin,pitch=grid(r)
    f=r['spread']/100
    a,b=radians(42*f),radians(9*f)
    step=pitch-9*f
    u,v=(x-16)*step,(y-16)*step
    z=(d-1.5)*(5+343*f)
    return (origin+u*cos(a)+z*sin(a),
            540+v*cos(b)+(z*cos(a)-u*sin(a))*sin(b))
