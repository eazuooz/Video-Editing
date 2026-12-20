"""One centimetre per tick in a 3.6 m display window, from inlet to outlet."""
import bread194 as model
VIEWS={i:i//3 for i in range(3,57)}
KEYS=tuple((i,60)for i in VIEWS)
SCENES=["open","open","open","step","open","crowd","open","open","open","open","open","open","hold","hold","close","pack","finish","open"]
RANGES={'open':(0,20,40,60),'step':(0,1,1,1),'crowd':(0,0,1,60),
        'hold':(60,60,60,60),'close':(0,15,20,24),'pack':(24,42,48,60),'finish':(60,68,75,90)}


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Invalid lesson clock')
    view=VIEWS[i]
    action=SCENES[view-1]
    cuts=(0,60,60,60) if view==12 else RANGES[action]
    a,b=cuts[i%3:i%3+2]
    t=a+((b-a)*tick+30)//60
    case='closed' if action in ('close','pack','finish') else 'open'
    return dict(id=i,view=view,tick=tick,clock=t,caseName=case)


def expected(row):
    if row!=pose(row['id'],row['tick']):raise ValueError('Clock mismatch')
    r=model.frame(row['caseName'],row['clock'])
    return {k:r[k] for k in ('lead','tail','gaps','front','totalWrites','movingSlot')}


def poses():
    rows=[]
    for i in VIEWS:
        prev=None
        for t in range(61):
            row=pose(i,t)
            if t%15==0 or (VIEWS[i]>=15 and row['clock']!=prev and row['clock']in (14,15,16,23,24,25,41,42,43,47,48,49,59,60,61,74,75,76)):
                rows.append(row)
            prev=row['clock']
    return rows
