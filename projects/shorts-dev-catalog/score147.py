"""Cue-specific viewing windows over an identical 60-frame-per-second experiment."""
import pulse147 as model

VIEWS = {i:i//3 for i in range(3,54)}
WINDOWS = (
    (0,3,18,32), (3,20,35,58), (5,28,42,59), (4,26,39,57),
    (0,3,26,55), (0,9,21,33), (0,1,3,6), (3,33,47,63),
    (63,65,70,75), (0,63,72,75), (0,2,8,18), (0,20,42,60),
    (0,3,72,75), (60,73,75,76), (0,25,75,84), (84,98,120,180),
    (0,30,75,180))
KEYS = tuple((i,60) for i in VIEWS)
MANUAL = ((0,"draw"), (60,"step"), (120,"step"), (180,"tap"))


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or tick not in range(61):
        raise ValueError("Invalid cue or phase")
    view = VIEWS[i]
    a,b = WINDOWS[view-1][i%3:i%3+2]
    return dict(id=i,view=view,tick=tick,clock=a+((b-a)*tick+30)//60)


def expected(row):
    if row!=pose(row["id"],row["tick"]):
        raise ValueError("Unexpected sample")
    f = row["clock"]
    coarse = row["view"]==14
    samples = [model.at(f-f%2,60) if coarse else model.at(f,60,MANUAL), model.at(f,60)]
    return [dict(ticks=min(s.tick,25),cell=s.cell,tenths=s.progress,raised=s.draw,
                 turn=s.pulse,reach=min(max(s.tick-21,0),4),hit=s.taps) for s in samples]


def poses():
    result=[]
    for cue in VIEWS:
        seq=[pose(cue,t) for t in range(61)]
        chosen={0,30,60}
        edges={2:(59,),7:(2,3),8:(32,33,62,63),9:(66,69,72,74,75),
               12:(59,60),13:(62,63,74,75),14:(73,74,75,76),16:(119,120,179,180)}
        for k in edges.get(VIEWS[cue],()):
            if seq[0]['clock']<=k<=seq[-1]['clock']:
                found=next((p for p in seq if p['clock']==k),None)
                if found:chosen.add(found['tick'])
        result.extend(seq[t] for t in sorted(chosen))
    return result
