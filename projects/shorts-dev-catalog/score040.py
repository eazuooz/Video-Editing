"""Timeline samples for two identically framed tracks at 60 Hz."""
from functools import lru_cache
from jump040 import jump, roll
GAME={1,7,15,29}
def scene(i):
    if not 1<=i<=35:raise ValueError(i)
    return 0 if i in GAME else 1+sum(i>k for k in (6,14,22,28))

# One tick is a simulation step. When explaining a result, hold the trace.
def span(i):
    return {2:(-10,-10),3:(-10,0),4:(0,0),5:(0,47),6:(47,58),
            8:(-21,-21),9:(-21,0),10:(0,21),11:(21,40),12:(-10,40),13:(40,48),14:(-10,48),
            16:(-9,0),17:(0,5),18:(5,14),19:(14,26),20:(26,47),21:(47,52),22:(0,47),
            23:(-8,24),24:(24,47),25:(-9,0),26:(0,18),27:(18,36),28:(36,50),
            30:(-10,0),31:(0,23),32:(23,34),33:(34,47),34:(47,51),35:(-10,58)}[i]

@lru_cache(None)
def lane(view,second,baseline=False):
    if view==2:
        return [(float(x),0.,float(v)) for x,v in roll(second and not baseline)]
    speed=4 if not second and view in (1,4) else 6
    release=5 if view==3 and not second else None
    brake=26 if view==5 and second else None
    return [(float(x),float(y),float(v)) for x,y,v,_ in jump(speed,release,brake)]

def pose(i,tick):
    view=scene(i)
    assert view and span(i)[0]<=tick<=span(i)[1]
    row=dict(id=i,view=view,tick=tick)
    for k in (0,1):
        path=lane(view,k,i<12)
        last=len(path)-1
        t=min(max(tick,0),last)
        x,y,v=path[t]
        if tick<0:
            if view==2:
                v=6*(21+tick)/21
                x=-(6+v)*(-tick)/120
            else:x=tick*v/60
        if tick<0 or view==2 and tick<last:mode=1;phase=round(x*40)%60
        elif view==2 or tick>last+10:mode=0;phase=tick%60
        elif tick<6:mode=2;phase=round(tick*59/6)
        elif tick<last:mode=3;phase=round(59*(tick-6)/(last-6))
        else:mode=4;phase=round((tick-last)*59/10)
        values=dict(x=round(x*10000),y=round(y*10000),speed=round(v*100),mode=mode,phase=phase)
        for key,value in values.items():row[key+str(k)]=value
        row['dots'+str(k)]=[dict(x=round(b*10000),y=round(c*10000)) for b,c,_ in path[:t+1:6]] if tick>=0 else []
    return row

def testposes():
    for i in range(1,36):
        if not scene(i):continue
        a,b=span(i)
        for t in sorted({a,b,(a+b)//2}|{t for t in (0,5,6,15,23,24,26,27,40,47) if a<t<b}):
            yield pose(i,t)
