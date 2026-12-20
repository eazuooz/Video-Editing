"""Paired front cameras and moving maps for the eight-block experiment."""
import stream184 as model

MODEL=model.report()
BASE=(345,735)
VIEWS={i:i//3 for i in range(3,57)}
TRIALS=('slow fast','slow fast','fast pause','whole fast','whole fast',
        'slow fast','slow fast','whole fast','fast pause','pause before',
        'fast exact','fast far','far wide','fast early','whole early',
        'fast early','fast early','fast pause')
CLOCK=((110,125,150,170),(0,60,120,120),(90,110,120,180),(0,45,75,90),
       (50,70,82,90),(90,90,120,150),(90,110,130,150),(150,168,180,210),
       (90,120,180,210),(30,90,150,210),(0,30,90,150),(60,90,120,150),
       (0,60,90,120),(60,85,90,120),(155,180,240,270),(0,45,90,150),
       (90,120,150,210),(90,120,150,180))
# Sample cue endpoints and densely bracket the focus block's transitions.
PHASES=('idle','read','unpack','place','ready','released')
KEYS=tuple((i,t) for i in VIEWS for t in ((58,60) if i in (20,23,26,29,41,45)
                                        else (59,60) if i==35 else (53,60) if i==43 else (60,)))


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Expected an experiment cue and integer progress 0..60')
    view=VIEWS[i]
    a,b=CLOCK[view-1][i%3:i%3+2]
    k=a+((b-a)*tick+30)//60
    return dict(id=i,view=view,tick=tick,clock=k,trials=TRIALS[view-1].split())


def state(row,j):
    name=row['trials'][j]
    # In D6 and D7 compare equal positions, with different elapsed times.
    k=row['clock']*(2 if row['view'] in (6,7) and j==0 else 1)
    f=model.frame(name,k)
    r=model.config(name)
    b=f['blocks']
    win=model.window(name)
    return dict(name=name,k=k,z=f['cart']['z'],speed=f['speed'],held=f['cart']['held'],
                ahead=0 if r.whole else r.ahead,sight=r.sight,crossX=f['cross']['x'],
                passed=f['passed'],ids=f['visibleCars'],slots=f['slots'],
                stages=[PHASES.index(p['stage']) for p in b],
                active=[int(p['visible'] and not p['missing']) for p in b],
                progress=b[2]['progress'],missing=b[2]['missing'],
                request=win['request'],needed=win['visible'],ready=win['ready'],
                entry=win['entry'],lane=[car['z'] for car in f['oncoming']])


def map_xy(r,j,x,z):
    return 892+3.6*x,BASE[j]+94-3.6*(z-r['z'])


def front_xy(r,j,x,y,z):
    d=z-r['z']
    if d<=.18:
        raise ValueError('Outside the driver camera')
    return 504+172*(x-3)/d,BASE[j]-25-172*(y-1.7)/d


def poses():
    rows=[]
    for i in VIEWS:
        last=None
        for t in range(61):
            r=pose(i,t)
            k=r['clock']
            if (k!=last and (k%6==0 or k%30 in (1,29))) or t in (0,30,60) or (i,t) in KEYS:
                rows.append(r)
            last=k
    return rows
