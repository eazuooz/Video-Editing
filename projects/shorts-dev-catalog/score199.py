"""Timing and orthographic camera layout for the 199 replay experiment."""
import json
import lap199 as model


VIEWS={i:i//3 for i in range(3,57)}
STAGES=(
    (70,95,120,120),(120,120,120,142),(0,0,0,0),(0,15,30,60),(60,74,75,105),
    (0,75,120,210),(75,119,120,152),(120,120,0,0),(0,120,185,210),
    (0,74,75,75),(75,76,105,120),(0,15,30,30),(30,45,60,120),
    (0,0,0,0),(0,0,0,0),(0,0,0,0),(75,120,120,120),(0,75,120,210),
)
SWITCH=(5,10,16,22,26,32,33,45,52)
KEYS=tuple((i,60) for i in VIEWS)+((4,0),(5,29),(10,29),(13,59),(16,29),(21,30),
    (26,29),(27,30),(32,29),(33,29),(38,0),(40,0),(43,30),(45,29),(52,29),(56,30))
SNAPS=(0,90,120,210)


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Expected a racing cue and an integer time 0..60')
    v=VIEWS[i]
    a,b=STAGES[v-1][i%3:i%3+2]
    t=(a*(60-tick)+b*tick+30)//60
    if i==25:
        t=0
    return dict(id=i,view=v,tick=tick,clock=t)


def poses():
    rows=[]
    for i in VIEWS:
        ts={0,30,60}
        if i in SWITCH:
            ts.update((29,31))
        if pose(i,60)['clock']-pose(i,0)['clock']>5:
            ts.update((10,20,40,50))
        if i in (8,18,19,20,23,27,28,34,40,41,54,55,56):
            ts.update((5,15,45,55))
        if i==13:
            ts.add(59)
        rows.extend(pose(i,t) for t in sorted(ts))
    return rows


def layout(r):
    """Kind, common clock, camera, centre X/Y, scale and actual render clip."""
    i,v,t,k=(r[key] for key in ('id','view','clock','tick'))
    if r!=pose(i,k):
        raise ValueError('Stale lap clock')
    if v in (14,15,16):
        return []
    if i>=52 and i<=53:
        if i==52 and k<30:
            return [('replay',120,'top',540,551,133,48,168,1032,902)]
        return [('replay',time,'top',171+j*246,540,53,58+j*246,295,284+j*246,768)
                for j,time in enumerate(SNAPS)]
    if v in (3,4,5):
        return [('replay',t,'top',771,541,113,522,184,1020,897)]
    if v in (1,7) or i==24:
        alt=i==5 and k>=30
        return [('replay' if alt else 'original',t,'stand' if v==1 and not alt else 'top',
                 540,551,133,48,168,1032,902)]
    other={9:'offset',11:'reverse',12:'slow',13:'slow',17:'reverse'}.get(v,'replay')
    if i==26 and k>=30:
        other='offset'
    if i==32 and k>=30:
        other='reverse'
    return [('original' if j==0 else other,120 if j==0 and v==2 else t,
             'stand' if j==0 and v in (2,18) else 'top',280+520*j,556,95,
             48+520*j,248,512+520*j,875) for j in range(2)]


def expected(r):
    cars=[]
    for case,t,view,cx,cy,scale,*clip in layout(r):
        f=model.frame(case,t)
        u,w=model.project(f,view)
        # Both cameras follow the centreline, never the car's lateral offset.
        a,b=model.project({'x':0,'z':50*t},view)
        x=cx+scale*(u-a)
        y=cy-scale*(w-b+(.8*.53 if view=='stand' else 0))
        cars.append(dict(kind=case,view=view,t=t,model=f,clip=clip,projected=[u,w],probe=[x,y]))
    return cars


def payload(row,first=False):
    sample=dict(pose=row)
    if first:
        tape=json.loads(model.tape())
        sample['record']=dict(rules=tape['rules'],hz=tape['hz'],start=tape['start'],
            events=[dict(stamp=t,right=k=='R',down=d) for t,k,d in tape['events']])
    return sample
