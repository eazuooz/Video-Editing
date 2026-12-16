"""Unity camp positions, one visitor per target. The lower camera looks straight down."""
from math import cos, sin, radians, pi
from crowd097 import (fire, table, formation, routes, same_mark, actor, CIRCLE, STARTS, FINISH,
                      slot_table, Seats, bench, ease, COSTS)

SCENES=[[2,2],[3,4],[5,5],[6,7],[8,9],[10,11],[13,14],[15,16],[17,17],[18,19],[20,21],[22,22],[23,24],[25,26],[27,27],[29,30],[31,32],[33,33],[34,35],[36,36],[37,38],[39,39],[41,42],[43,43],[44,45],[46,46],[47,48],[50,50],[51,52],[53,53],[54,55],[56,57],[58,59],[60,61],[62,62],[63,64],[65,66],[67,67],[68,69],[70,70],[71,72],[73,74],[75,76],[78,78],[79,81]]
VIEWS={i:j for j,(a,b) in enumerate(SCENES,1) for i in range(a,b+1)}
TICKS={i:(56 if v in (1,2,4,5,6,9,10,11,14,15,17,19,21,22,25,27,30,31,32,34,37,43,45) else 36)
       for i,v in VIEWS.items()}


def camera(setup,v,t):
    # Focus on the whole ring first, and shift to the open spot during handover.
    if setup==1:
        if v==2:
            return [35,-9,11.8,0,0,-2.55],[90,0,11.,0,0,-2.6]
        if v in (3,4,5,6):
            return [40,-12+13*t,11.6,0,.5,0],[90,0,13.6,0,0,0]
        if v in (7,8,9,10,14,15):
            return [36,-5,10.9,2.1,.83,0],[90,0,13.6,1.09,0,0]
        return [34,-8+5*t,16.4,0,.75,0],[90,0,18.,0,0,0]
    if setup==2:
        return [30,-11+5*t,12.4,0,.86,-.4],[90,0,13.8,0,0,-.37]
    if setup==3:
        return [31,-6,13.6,0,.75,-.2],[90,0,13.8,0,0,-.2]
    return [35,0,16.,.42,.78,-.5],[90,0,19.2,.42,0,-.5]


def close_visit(t):
    # Show the two contenders before they exit the foreground of the close-up.
    people,slots=fire(1,t)
    people.append(actor(1,(4.,1.03),(4.,1.03),1,CIRCLE[0]))
    return people,slots


def act(v,i,t):
    if v==1:
        return fire(6,t)
    if v==2:
        return same_mark(t)
    if v<=5:
        return [],[]
    if v==6:
        return [],slot_table(Seats(CIRCLE))[:min(6,int(t*12)+1)]
    if v in (7,8):
        people,slots=close_visit(0)
        slots[0].update(status=0,guest=-1)
        return people,slots
    if v<=10:
        return close_visit(.24*t if v==9 else min(1,.24+1.05*t))
    if v==11:
        return fire(6,t)
    if v in (12,13):
        return fire(7,1)
    if v in (14,15):
        people,slots=fire(7,1,depart=.45*t if v==14 else .45+.55*t)
        return [a for a in people if a['id'] in (0,1,5,6)],[slots[j] for j in (0,1,5)]
    if v==16:
        return [],wall_slots()
    if v==17:
        return fire(6,t,wall=True)
    if v==18:
        return [],[]
    if v==19:
        return [],slot_table(Seats(bench(5,1.32,0)))[:min(5,int(t*10)+1)]
    if v==20:
        people,slots=table(2,0)
        people[0]=actor(0,(.03,-2.2),(0.,0.),0)
        people[1]=actor(1,(.46,-3.02),(1.32,0.),0)
        return people,slot_table(Seats(bench(5,1.32,0)))
    if v==21:
        people,slots=table(2,max(0,2*t-1))
        if t<.5:
            people,slots=table(1,t*2)
            people.append(actor(1,(.46,-3.02),(1.32,0.),0))
        else:
            people[1]=actor(1,(.46,-3.02),(1.32,0.),2*t-1)
        return people,slots
    if v==22:
        return table(3+min(2,int(t*3)),1 if t==1 else (3*t)%1)
    if v==23:
        return formation(t,1.2)
    if v==24:
        people,_=formation(0,1.2)
        return people,slot_table(Seats(bench(5,1.20,1.)))
    if v==25:
        return formation(t,1.2)
    if v==26:
        return formation(1,1.2)
    if v==27:
        starts=bench(5,1.2,1.)
        goals=bench(5,2.15,1.)
        actors=[actor(j,x,y,t,(y[0],2.))for j,(x,y)in enumerate(zip(starts,goals))]
        return actors,formation(t,2.15)[1]
    if v==28:
        return routes('first',0,0)[0],[]
    if v==29:
        return routes('first',0,0)
    if v==30:
        return routes('first',0,1)
    if v==31:
        return routes('first',0,2 if i==54 else 3)
    if v==32:
        return routes('first',0)
    if v==33:
        return routes('order',0,0)
    if v<=36:
        return routes('order',0)
    if v==37:
        return routes('order' if i==65 else 'minimum',0)
    if v==43:
        return routes('minimum',t)
    return routes('minimum',0)


def wall_slots():
    places=Seats(CIRCLE)
    for j,(_,z) in enumerate(CIRCLE):
        if z>1:
            places.close(j)
    return slot_table(places)


def pose(i,tick):
    v=VIEWS[i]
    if type(tick) is not int or not 0<=tick<=TICKS[i]:
        raise ValueError("Invalid camp tick")
    a,b=SCENES[v-1]
    t=(i-a+tick/TICKS[i])/(b-a+1)
    setup=1 if v<=17 or v==45 else 2 if v<=22 else 3 if v<=27 else 4
    people,slots=fire(6,t) if v==45 else act(v,i,t)
    above,below=camera(setup,v,t)
    span=2.4*(ease(t) if v==4 else 1.) if setup==1 and v>=4 else 0
    if v==2:
        marks=[(p['x'],0,p['y']) for p in people]
    elif v in (7,8,9,10):
        marks=[(p['x'],0,p['y']) for p in people]+[(2.4,0,0)]
    elif v in (14,15):
        marks=[(p['x'],0,p['y']) for p in people if p['id'] in (0,6)]+[(2.4,0,0)]
    elif setup==1:
        marks=[(-2.4,0,0),(0,.44,0),(2.4,0,0)]
    elif setup==2:
        marks=[(-2.64,0,0),(0,0,0),(2.64,0,0)]
    elif setup==3:
        marks=[(p['x'],0,p['y']) for p in people[::2]]
    else:
        marks=[(p['x'],0,p['y']) for p in people]
    return dict(id=i,view=v,tick=tick,step=TICKS[i],setup=setup,time=t,span=span,
                wall=int(v in (16,17)),guides=int(v not in (7,8,24,33,41)),
                people=people,slots=slots,marks=[x for q in marks for x in q],
                above=above,below=below)


def markers(s,k):
    return [s['marks'][i:i+3]for i in (0,3,6)]


def project(cam,pos,panel):
    pitch,yaw,span,*focus=cam
    a,b=radians(pitch),radians(yaw)
    x,y,z=(v-f for v,f in zip(pos,focus,strict=True))
    h=cos(b)*x-sin(b)*z
    v=cos(a)*y+sin(a)*(sin(b)*x+cos(b)*z)
    return 540+h*1080/span,270+540*panel-v*1080/span


def testposes():
    for i,last in TICKS.items():
        for tick in (0,last//4,last//2,last*3//4,last):
            yield pose(i,tick)
