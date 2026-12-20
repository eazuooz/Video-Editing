"""One 60 Hz surveyor. Hold the camera and pose fixed during A/B changes."""
from functools import lru_cache
import edge159 as model

CUES=tuple(range(3,57))
VIEWS={i:i//3 for i in CUES}
KEYS=tuple((i,60) for i in CUES)
SWITCHES=(5,7,10,16,25,28,40,48,55)
DETAIL=(3,4,12,21,22,30,37,38,42,51,52,53)
RADIUS=5


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or tick not in range(61):
        raise ValueError('Unknown line or time')
    after=tick>=30
    clock=(i-3)*60+tick if i in (3,4) else 40*(i-51)+(2*tick+1)//3 if 51<=i<=53 else 0
    case='plain'
    if i==5 and after or i==28 and after or 29<=i<=35 or i==55 and after or i==56:
        case='both'
    elif i==16 and after or 17<=i<=20:
        case='depth'
    elif i==25 and after or 26<=i<=27 or i==28:
        case='normal'
    elif i in (38,42):
        case='grow'
    elif i==48 and after or i in (49,50):
        case='blocked'
    elif 39<=i<=54 or i==55:
        case='hull'
    mode=model.CASES.index(case)
    width=(12*tick+30)//60 if case=='grow' else 12 if case in ('hull','blocked') else 0
    parts={s['name']:s for s in model.scene(clock)}
    return dict(id=i,view=i//3,tick=tick,clock=clock,mode=mode,width=width,
                front=int(i in (38,39) or i==40 and not after),
                select=int(i==7 and after or i==8),depthMap=int(i==10 and after or 11<=i<=14),
                centre=parts['coat']['xz'][2][0],bob=458-parts['coat']['top'],
                swing=parts['rightBoot']['bottom']-817+458-parts['coat']['top'])


def poses():
    return [pose(i,t) for i in CUES for t in sorted({0,30,60}
            | ({29,31} if i in SWITCHES else set()) | ({15,45} if i in DETAIL else set()))]


@lru_cache(maxsize=256)
def _measure(mode,clock,width,front):
    case=model.CASES[mode]
    base=model.frame(case,clock)
    solids=model.scene(clock,case=='blocked')
    expanded=[model.expand(x,width) for x in solids if x['selected']]
    foreground=model.scan(solids)
    shell=model.scan(expanded,back=not front)
    rim=[x for x,b in enumerate(shell) if width and b and b.z<foreground[x].z]
    points=[base['probes'][k]['x'] for k in ('tree','left','shoulder','fold','right')]
    def values(h):
        return [round(h.z*1000),*[round(v*1000) for v in h.n]] if h else [0]*4
    reads=[v for j in points for x in (j-1,j) for v in values(foreground[x])]
    left,mid,right=points[1],points[3],points[4]
    copy=[v for x in (left-1,mid,right) for v in values(shell[x])] if width else [0]*12
    marks=[x for edge in base['screen'] for x in range(edge-RADIUS,edge+RADIUS)]
    return dict(depth=base['edges']['depth'],normal=base['edges']['normal'],
                marks=model.spans(marks+rim),samples=reads,copy=copy)


def expected(row):
    if row!=pose(row['id'],row['tick']):
        raise ValueError('Incorrect rig, effect or cue')
    return _measure(row['mode'],row['clock'],row['width'],row['front'])
