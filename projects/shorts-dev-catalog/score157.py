"""Cues map to actual rigid ball samples or deliberately placed pair centres."""
import flow157 as model

VIEWS={i:i//3 for i in range(3,54)}
KEYS=tuple((i,60) for i in VIEWS)
WINDOWS=(
    (0,18,36,52),(0,8,16,23),(0,7,15,23),
    (18,23,25,37),(25,30,35,41),(25,40,41,42),
    (42,54,56,60),(0,8,16,23),
    (0,3,7,12),(12,15,19,22),(22,23,24,25),
    (12,15,17,25),(25,28,29,29),(29,29,60,91),
    (91,101,110,120),(8,24,35,36),(36,36,36,36))


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Invalid cue or phase')
    v=VIEWS[i]
    a,b=WINDOWS[v-1][i%3:i%3+2]
    return dict(id=i,view=v,tick=tick,clock=a+((b-a)*tick+30)//60)


def expected(row):
    if row!=pose(row['id'],row['tick']):
        raise ValueError('Incorrect sample')
    t,v=row['clock'],row['view']
    pair=9<=v<=15
    f=model.seam(t) if pair else model.tank(t)
    pos=[[x,y if pair else y-250] for x,y in f['drops']]
    mid=model.value([0,0 if pair else f['drops'][1][1]],f['drops'])
    return dict(pair=pair,x=[p[0] for p in pos],y=[p[1] for p in pos],
                gate=not pair and not f['removed'],glow=9<=v<=10 or (v==11 and row['id']<35),
                mid=mid,joined=mid>=model.LEVEL)


def poses():
    rows=[]
    for cue in VIEWS:
        seq=[pose(cue,t) for t in range(61)]
        chosen={0,30,60}
        marks={4:[23,24,25],6:[40,41,42],7:[42,44,45,49,51],13:[28,29],
               14:[29,60,90,91],15:[91,92,93],16:[23,24,25,31,32,33,34,35,36]}
        for mark in marks.get(VIEWS[cue],[]):
            match=next((q for q in seq if q['clock']==mark),None)
            if match:chosen.add(match['tick'])
        rows.extend(seq[k] for k in sorted(chosen))
    return rows
