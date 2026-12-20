"""One fixed harbour. Only the introductory rig is articulated."""
import focus155 as model

VIEWS={i:i//3 for i in range(3,57)}
CUES=tuple(VIEWS)
KEYS=tuple((i,60) for i in CUES)
WINDOWS=(
    ('day',0,40,80,120),('day',0,60,72,120),('day',0,60,75,120),
    ('day',0,60,72,120),('day',0,40,80,120),('sun',0,15,85,120),
    ('sun',0,15,85,120),('night',0,30,90,120),('day',0,40,80,120),
    ('lamp',0,40,80,120),('lamp',0,40,80,120),('focus',0,60,120,120),
    ('bloom',0,0,25,120),('bloom',120,120,30,0),('vignette',0,30,70,120),
    ('lamp',0,0,0,120),('final',120,120,120,120),('lamp',0,0,0,120))
DETAIL=(6,8,10,11,12,14,19,20,22,23,25,28,36,37,41,43,46,47,50,56)


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or tick not in range(61):
        raise ValueError('unknown cue or phase')
    v=VIEWS[i]
    mode,*times=WINDOWS[v-1]
    a,b=times[i%3:i%3+2]
    f=(a*(60-tick)+b*tick+30)//60
    if (v==8 and f>=60) or (v==9 and f>=60):
        mode='lamp'
    if v in (16,18) and f>=60:
        mode='final'
    def excursion(peak):
        return (min(f,120-f)*peak+30)//60
    return dict(id=i,view=v,tick=tick,clock=f,mode=model.CASES.index(mode),
                yaw=excursion(80) if v==2 else 0,slide=-excursion(155) if v==4 else 0,
                lift=excursion(68) if v==3 else 0)


def poses():
    out=[]
    for i in CUES:
        ts={0,30,60}
        if i in DETAIL:
            ts.update((15,45))
        if i in (25,28,50,56):
            ts.update((29,31))
        out.extend(pose(i,t) for t in sorted(ts))
    return out


def frame(row):
    if row!=pose(row['id'],row['tick']):
        raise ValueError('incorrect time, rig or effect')
    return model.frame(model.CASES[row['mode']],row['clock'])


def expected(row):
    state=frame(row)
    return dict(day=int(state['day']),lit=int(state['lit']),sunX=round(60*state['sun'][0]) if state['day'] else 0,
                **{k:round(state[k]*120) for k in ('focus','bloom','vignette')},
                dots=sum(c!='.' for r in model.KEEPER for c in r))


# Native pixel probes. Measurements that depend on the plate are taken only after the rig is reset.
POINTS=((344,761),(352,761),(536,516),(544,516),(328,271),(336,271),
        (718,540),(731,540),(311,339),(324,339),(540,540),(300,540),(60,540),
        (764,636),(828,636),(956,636),(236,406),(428,406),(652,534),(972,534),
        (700,540),(293,339))
