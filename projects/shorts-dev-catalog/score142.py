"""Drive a common 60 Hz track. Cue phase is independent of experiment time."""
import mask142 as model

# The four boundaries in each shot belong to three consecutive sentences.
SCENES = {
    1: ('allowed', (90,110,128,149), (0,0,0)),
    2: ('allowed', (149,151,162,179), (0,0,0)),
    3: ('all', (54,71,82,89), (2,2,2)),
    4: ('all', (89,90,103,129), (2,2,2)),
    5: ('all', (129,137,144,149), (0,1,1)),
    6: ('all', (39,46,53,60), (1,2,3)),
    7: ('all', (60,63,66,69), (0,0,4)),
    8: ('allowed', (31,46,57,68), (1,2,0)),
    9: ('all', (68,70,71,72), (0,0,2)),
    10:('all', (72,89,90,141), (2,2,0)),
    11:('deny-shards',(72,76,81,89), (2,3,3)),
    12:('deny-shards',(89,90,141,147), (3,0,3)),
    13:('allowed',(36,48,60,71), (0,1,4)),
    14:('allowed',(71,72,78,89), (2,2,0)),
    15:('stale',(48,71,89,108), (2,2,2)),
    16:('recheck',(48,71,89,108), (2,2,2)),
    17:('allowed',(89,90,144,161), (1,0,0))
}
VIEWS={i:i//3 for i in range(3,54)}
KEYS=tuple((i,60) for i in VIEWS)
SKINS=('courier','parcel','glass','none')


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Unknown cue or phase')
    v=VIEWS[i]
    mode,clock,focus=SCENES[v]
    start,end=clock[i%3:i%3+2]
    t=start+((end-start)*tick+30)//60
    return dict(id=i,view=v,clock=t,tick=tick,mode=model.MODES.index(mode),focus=focus[i%3])


def camera(row):
    if row['view']<=2:
        return (.36,.36,6.25,39.)
    return (-.375,1.32,7.84,50.)


def frame(row):
    return model.frame(model.MODES[row['mode']],row['clock'])


def expected(row):
    if row!=pose(row['id'],row['tick']):
        raise ValueError('Mismatched scene or clock')
    s=frame(row)
    return dict(x=float(s['playerXZ'][0]),skin=SKINS.index(s['draw']),allowed=s['panel'],
                saved=s['selected'] or 0, broken=int(s['lamp']=='broken'),
                reveal=int(s['overlayRevealsDriver']), driver=1)


def poses():
    out=[]
    for i in VIEWS:
        group=[pose(i,t) for t in range(61)]
        keys={0,30,60}
        for t,row in enumerate(group):
            if t and group[t-1]['clock']!=row['clock'] and row['clock'] in (72,90,150):
                keys.update([t-1,t])
        if i in (3,4,5,7,14,32,37,47,50,52):
            keys.update((15,45))
        out.extend(group[t] for t in sorted(keys))
    return out
