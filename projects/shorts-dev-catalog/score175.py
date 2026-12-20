"""Native pilot beats. Presentation phases can hold or revisit a simulation tick."""
import math
import seat175 as model

CUES=tuple(range(3,57))
VIEWS={i:i//3 for i in CUES}
KEYS=tuple((i,60) for i in CUES)
PHASES=('watch','refused','put','reach','lift','read')
MODES=('walk','sit','drink','stretch','wait','leave','done')
ITEMS=('free','cup','book')
CLOCKS=(
    (30,60,100,150),(0,20,40,59),(20,24,30,42),(24,29,38,50),(40,45,50,55),
    (0,20,40,59),(0,20,40,59),(0,20,40,59),(0,20,40,59),(30,45,55,59),
    (59,60,65,75),(59,60,60,60),(60,68,75,82),(82,90,110,120),
    (120,150,155,165),(0,0,0,0),(0,45,90,150),(0,15,120,300))
EXTRA={3:(58,),4:(21,23,43,45),5:(23,24,42,59),9:(15,45),11:(9,18,26,35,43,52),
       14:(4,8,12,16,20,24,28,32,36,40,44,48,52,56),
       33:(29,),36:(29,),42:(52,),43:(3,15,45),44:(30,54),45:(4,10,20,40,50,58),
       50:(8,15,23,38,45,53),52:(20,),53:(29,31,59),54:(4,48),
       55:(26,27,42,59),56:(10,19,20,21,22,40,58,59)}
FOCUS={6:1,7:2,8:3,18:1,19:1,20:1,21:2,22:2,23:5,24:3,25:3,26:3,
       27:1,28:2,29:3,30:4,31:4,32:4,33:2,34:3,37:1,38:1,
       39:2,40:2,41:2,42:2,43:4,44:4,45:4,46:4,47:1}


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Unknown cue or presentation phase')
    v=VIEWS[i]
    name='retry' if v==18 else 'unsafe' if v>=16 else 'blocked' if v in (10,11) else 'switch'
    a,b=CLOCKS[v-1][i%3:i%3+2]
    t=(a*(60-tick)+b*tick+30)//60
    # Include both sides of the handover and the last walking frame.
    if i==55:
        t=59 if tick==26 else 60 if tick==27 else t
    if i==56:
        t={20:179,21:180,59:299}.get(tick,t)
    mode=1 if v==3 or i in (15,16) else 2 if v==4 else 3 if v==16 else 0
    value=0
    if mode==1:
        value=7 if i in (9,15,16) else 0 if i==10 else (7*tick+30)//60
    elif mode==2:
        value=(3,4,5)[i-12]+((tick+30)//60 if i<14 else (tick+2)//4)
    elif mode==3:
        value=0 if i==48 else (3*tick+30)//60 if i==49 else 3+(6*tick+30)//60
    return dict(id=i,view=v,tick=tick,clock=t,scene=model.CASES.index(name),
                mode=mode,value=value,focus=FOCUS.get(i,0))


def poses():
    return [pose(i,t) for i in CUES for t in sorted({0,30,60,*EXTRA.get(i,())})]


def frame(row):
    if row!=pose(row['id'],row['tick']):
        raise ValueError('Unbound seat pose')
    return model.frame(model.CASES[row['scene']],row['clock'])


def expected(row):
    f=frame(row)
    if row['view']<=15:
        return dict(phase=PHASES.index(f['phase']),active=sum(1<<j for j,k in enumerate(model.RULES) if k in f['active']),
                    left=ITEMS.index(f['held'][0]),right=ITEMS.index(f['held'][1]),
                    refused=int(f['rejected']),owner=-1,count=int(f['seatUsed']),
                    a=-1,b=-1,x=0,y=0)
    return dict(phase=-1,active=0,left=0,right=0,refused=0,owner=f['owners'][0],
                count=len(f['occupants']),a=MODES.index(f['actions'][0]),
                b=MODES.index(f['actions'][1]),x=f['xCm'][0],y=f['xCm'][1])


def circuit(row):
    """Four RGB lamp statuses. 0 free, 1 in use, 2 collision, 3 required."""
    s=expected(row)
    if row['view']>=16:
        return [1,2 if s['count']==2 else int(s['count']>0),3 if s['owner']>=0 else 0,3]
    if row['view']==10:
        return [0,3,3,3]
    if s['refused']:
        return [1,0,2,2]
    return [1,int(s['left']>0),int(s['right']>0),int(bool(s['active']&12))]


def project(point):
    x,y,z=point
    return [380-4.2*x,792-4.2*(math.sqrt(.75)*y-.5*z)]


def pair_x(x):
    return 425+1.95*x
