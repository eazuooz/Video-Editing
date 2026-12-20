"""197 observer, rider and overhead cameras. Distances in metres, timing at 60 Hz."""
import math
import gate197 as model

MODEL=model.report()
VIEWS={i:i//3 for i in range(3,57)}
KEYS=tuple((i,t) for i in VIEWS for t in ((0,30,60) if i in (11,14,22,29,34,46,53,55) else (60,)))
CLOCK=((20,32,48,70),(0,10,20,30),(30,30,30,30),(30,30,30,30),(30,30,30,30),
       (41,48,48,48),(30,35,36,37),(37,40,45,48),(47,47,47,48),(46,47,48,50),
       (50,59,60,68),(48,48,48,48),(48,48,48,48),(0,30,36,60),
       (0,30,36,60),(0,30,48,65),(48,60,78,96),(25,45,51,72))
EYE={10:(0,120),11:(120,-120),12:(-120,-60),13:(-60,0),14:(0,120)}
C=math.sqrt(3)/2
LATERAL=.20
HEIGHT=math.sqrt(1-LATERAL**2)
GOLD,MINT=0xffcc39,0x71fcec


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Expected a 197 test cue and progress 0..60')
    v=VIEWS[i]
    def ramp(a,b):
        return a+((b-a)*tick+30)//60
    k=ramp(*CLOCK[v-1][i%3:i%3+2])
    width=0 if v==14 else 100 if v==15 else 200
    return dict(id=i,view=v,tick=tick,clock=k,width=width,eyeCm=ramp(*EYE.get(i,(0,0))),
                rider=v in (9,10,11,18),fixedView=v==3,whole=i==15,duplicate=i in (19,20),
                plan=v in (12,13),wrong=v==12,caliper=14<=v<=16)


def mount(row,side,k):
    if row['duplicate']:
        return (275,803,174) if not side else (805,803,174)
    scale=min(240.,315/(abs(k)/100+.6))
    return (491,799,scale) if not side else (589,866,scale)


def badge(row,n,k):
    """The data lights follow the clipped rigid body. Each centre has one owner."""
    zcm=k+model.MARKS[n%6]
    side=n//6 if row['duplicate'] else int(zcm>=0)
    x,y,s=mount(row,side,k)
    z=zcm/100
    return [x+s*z*(C if side else 1),y+s*(.31*LATERAL-(.5*HEIGHT*z if side else 0)),s*.078]


def state(row):
    f=model.frame(row['clock'],row['width'])
    observer=model.sight(row['eyeCm']/100)
    eye=f['source'] if row['rider'] else observer['camera']
    remote=f['virtual'] if row['rider'] else model.linked(eye)
    if row['fixedView']:
        remote=model.sight()['virtual']
    parts=f['slices']
    count=[sum(len(p['marks']) for p in parts if p['side']==s) for s in 'AB']
    length=[sum(p['lengthCm'] for p in parts if p['side']==s) for s in 'AB']
    target=model.transfer([.4,2.25,6.]) if row['rider'] else observer['target']
    u,v,d=model.project(remote,target)
    return dict(position=f['position'],forward=f['forward'],up=f['up'],velocity=f['velocity'],
                a=f['a'],b=f['b'],sourceEye=eye['eye'],virtualEye=remote['eye'],
                virtualLook=remote['forward'],virtualUp=remote['up'],
                riderEye=f['eye']['eye'],handoff=f['handoff'],owner=f['owner'],
                stopped=f['stopped'],fits=f['fits'],centre=f['centreCm'],counts=count,lengths=length,
                clearance=row['width']//2-70,beacon=[540+.8*(u-540),380+.8*(v-540),d],
                predicted=([0.,0.,1.5] if row['wrong'] else [1.5*C,.75,0.]),
                marks=[v for n in range(12 if row['duplicate'] else 6)
                       for v in badge(row,n,f['centreCm'])])


def poses():
    rows=[]
    for i in VIEWS:
        first=pose(i,0)
        seen=set()
        for t in range(61):
            r=pose(i,t)
            k=r['clock']
            sample=(k,r['eyeCm'])
            near=k in range(34,63)
            if (i,t) in KEYS or t in (0,30,60) or (sample not in seen and
                    (near or k%3==0 if r['eyeCm']==first['eyeCm'] else t%5==0)):
                rows.append(r)
            seen.add(sample)
    return rows
