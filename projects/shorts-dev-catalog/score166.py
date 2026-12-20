"""Match continuous motion to twelve saved dance pictures over two seconds."""
import flip166 as model

VIEWS={i:i//3 for i in range(3,54)}
KEYS=tuple((i,60) for i in VIEWS)
WINDOWS=((0,20,30,60),(15,30,45,60),(0,10,20,30),(0,15,30,30),
         (30,30,30,30),(30,30,30,30),(0,10,20,20),(20,20,20,20),
         (0,40,80,120),(0,20,40,60),(60,80,100,120),(0,0,0,30),
         (0,15,30,30),(30,30,45,45),(0,40,80,120),(0,30,45,60),(0,20,40,60))


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Invalid cue or phase')
    a,b=WINDOWS[VIEWS[i]-1][i%3:i%3+2]
    return dict(id=i,view=VIEWS[i],tick=tick,clock=a+((b-a)*tick+30)//60)


def expected(row):
    if row!=pose(row['id'],row['tick']):
        raise ValueError('Incorrect sample')
    v,i,t=row['view'],row['id'],row['clock']
    panels=[]
    for side in (0,1):
        low=v in (1,6,7,8,10,15,17) or side==1 and v in (2,4,5,9)
        snapped=low and v in (1,9,10,15,17)
        moment=model.cel(t)*10 if snapped else t
        shift=v>=13 and side==1
        coat='berry' if side and v in (1,10,11,12) else 'mint'
        yaw=60-2*(t-15) if v==2 and side==0 else 0
        who=model.sample(moment,coat,shift,yaw)
        panels.append(dict(moment=moment,low=low,delayed=shift,yaw=yaw,
                           berry=coat=='berry',rig=v==3 and side==0,
                           mitt=v==12 and ((side==0 and i==36) or (side==1 and i>=37)),
                           spoon=v>=16,normal=side==1 and i in (23,24,25),
                           lit=v==8 and side==0,soft=v==6 and side==0,
                           hands=[who['joints'][k+'Hand'] for k in ('left','right')]))
    return panels


def poses():
    result=[]
    for cue,v in VIEWS.items():
        seq=[pose(cue,t) for t in range(61)]
        selected={0,30,60}
        if v in (1,9,10,15,17):
            for t in range(1,61):
                if model.cel(seq[t]['clock'])!=model.cel(seq[t-1]['clock']):
                    selected.update((t-1,t))
        if v in (2,4,11,12,13,14,16):
            selected.update((15,45))
        result.extend(seq[t] for t in sorted(selected))
    return result
