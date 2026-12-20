"""One tick per film frame. Inspect every jump onset, pose boundary and label change."""
import pose186 as model
VIEWS={i:i//3 for i in range(3,57)}
KEYS=tuple((i,60)for i in VIEWS)+tuple((31,t)for t in (0,15,30,45))
SCENES=["keys","between","ink","idle","twelve","compare","fast","fast","floor","jump","jump","floor","turn","layer","line","finish","compare","jump"]


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Invalid lesson clock')
    view=VIEWS[i]
    case=SCENES[view-1]
    cuts=(0,20,40,60)
    if view in (7,8):cuts=(0,3,5,60)
    if view in (10,11):cuts=(10,11,12,15) if view==10 else (11,12,15,41)
    if view==5:cuts=(0,1,4,5)
    if view==1:cuts=(0,15,30,45)
    a,b=cuts[i%3:i%3+2]
    t=a+((b-a)*tick+30)//60
    return dict(id=i,view=view,tick=tick,clock=t,caseName=case)


def expected(r):
    if pose(r['id'],r['tick'])!=r:raise ValueError('Clock mismatch')
    return model.frame(r['caseName'],r['clock'])


def poses():
    rows=[]
    for i in VIEWS:
        ticks={0,15,30,45,60}
        prev=-1
        for t in range(61):
            clock=pose(i,t)['clock']
            if clock!=prev and t and VIEWS[i] in (5,7,8,10,11,13,18) and clock in (3,5,10,11,12,14,15,16,29,47,50):
                ticks.update((t-1,t))
            prev=clock
        rows.extend(pose(i,t)for t in sorted(ticks))
    return rows
