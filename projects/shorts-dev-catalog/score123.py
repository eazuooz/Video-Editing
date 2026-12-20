"""D1–D17. Positions in dm, time in native 120 Hz ticks for the final drive."""
from collections import deque
from fractions import Fraction as F
from math import atan2,ceil,degrees,dist,sqrt

import passage123 as lab

CUES = ((5,7),(8,9),(10,13),(14,17),(18,20),(21,24),(25,29),(30,32),(33,35),
        (36,38),(39,41),(42,45),(46,48),(49,52),(53,55),(56,60),(64,68))
VIEWS = {i:j for j,(a,b) in enumerate(CUES,1) for i in range(a,b+1)}
DATA = lab.report()
POINT,SAFE,GRID = DATA['point'],DATA['robot'],DATA['grid']
A,B = lab.START,lab.END
MID = [A,*[(x,(l+h)/2) for x,l,h in POINT['gates']],B]
ROUTES = {'grid':GRID['via'],'point':POINT['path'],'safe':SAFE['path'],
          'direct':[A,B],'middle':MID}
LENGTH = {name:sum(dist(a,b) for a,b in zip(seq,seq[1:])) for name,seq in ROUTES.items()}
LIMIT = F(300,7)
BLUE,MINT,GOLD,RED,IVORY,DIM,TEAL = range(1,8)
HZ = 120


def toward(a,b):
    return degrees(atan2(b[1]-a[1],b[0]-a[0]))


def delta(a,b):
    return (b-a+180)%360-180


def lerp(a,b,u):
    return tuple(x+(y-x)*u for x,y in zip(a,b,strict=True))


def at(route,length):
    seq = ROUTES[route]
    for p,q in zip(seq,seq[1:]):
        whole = dist(p,q)
        if length<=whole or q==B:
            return lerp(p,q,max(0,min(1,length/whole))),toward(p,q)
        length-=whole
    raise ValueError('Empty route')


def drive():
    # A rest-to-rest cubic on each straight and each pivot. The maximum speed
    # is 1.5*distance/time and maximum acceleration is 6*distance/time^2.
    clock,length,heading = 0,0,None
    phases = []
    def add(kind,size,v,a,h,s):
        nonlocal clock
        ticks = ceil(HZ*max(1.5*size/v,sqrt(6*size/a)))
        phases.append(dict(phase=kind,begin=clock,end=clock+ticks,yaw=h,arc=s))
        clock+=ticks
    for p,q in zip(SAFE['path'],SAFE['path'][1:]):
        angle = toward(p,q)
        if heading is not None:
            turn = delta(heading,angle)
            add('turn',abs(turn),135,285,(heading,heading+turn),(length,length))
        heading = angle
        add('move',dist(p,q),17,21,(angle,angle),(length,length+dist(p,q)))
        length+=dist(p,q)
    return phases


PHASES = drive()


def drive_tick(t):
    """Retain every brake, pivot and restart exactly in the last 61 samples."""
    knots = [0]+[round((d['end']-PHASES[1]['begin'])*60/
                        (PHASES[-1]['end']-PHASES[1]['begin'])) for d in PHASES[1:]]
    for d,a,b in zip(PHASES[1:],knots,knots[1:]):
        if a<=t<=b:
            return round(d['begin']+(d['end']-d['begin'])*(t-a)/(b-a))
    raise ValueError('Control sample')


def motion(t):
    if not 0<=t<=PHASES[-1]['end']:
        raise ValueError('Clock outside controlled drive')
    d = next(phase for phase in PHASES if phase['end']>=t)
    u = (t-d['begin'])/(d['end']-d['begin'])
    f = u*u*(3-2*u)
    slope = 6*u*(1-u)*HZ/(d['end']-d['begin'])
    (a,b),(h,k) = d['arc'],d['yaw']
    return dict(phase=d['phase'],clock=t,arc=a+f*(b-a),heading=h+f*(k-h),
                speed=slope*(b-a),rate=slope*(k-h))


def aperture(i,t):
    # A moving cross-section of the second rectangle. The two *fixed*
    # portals at 30 and 50 have no common slope in this example.
    u = F(t,60)
    if i in (36,37,38):
        x = F(30)
    elif i==39:
        x = 30+4*u
    elif i==40:
        x = 34+5*u
    elif i==41:
        x = 39+3*u
    elif i==42:
        x = 42+(LIMIT-42)*t/10 if t<=10 else LIMIT+(50-LIMIT)*(t-10)/50
    elif i==43:
        x = F(50)
    else:
        raise ValueError('Not a section of the first cone')
    lo = max(F(35,15),F(35)/(x-15))
    hi = min(F(65,15),F(65)/(x-15))
    return dict(section=float(x),lo=float(lo),hi=float(hi),gap=float((hi-lo)*(x-15)),
                state='open' if hi>lo else 'touch' if hi==lo else 'closed')


def point_gap(p):
    x,z = p
    candidates = [(0,z),(140,z),(x,0),(x,80)]
    for a,b,c,d in lab.WALLS:
        candidates.append((min(c,max(a,x)),min(d,max(b,z))))
    q = min(candidates,key=lambda v:dist(p,v))
    return q,dist(p,q)


def costs():
    # The length already paid is independent of the heuristic. Check it against
    # shortest four-neighbour distances without assuming the order popped by A*.
    work = deque([A])
    paid = {A:0}
    tiles = set(GRID['tiles'])
    while work:
        x,y = work.popleft()
        for p in [(x+10,y),(x-10,y),(x,y+10),(x,y-10)]:
            if p not in paid and p in tiles:
                paid[p] = paid[x,y]+1
                work.append(p)
    return [(paid[p],(abs(p[0]-B[0])+abs(p[1]-B[1]))//10) for p in GRID['lookedAt']]


COST = costs()


def fixture():
    def points(seq):
        return [dict(x=x,z=z) for x,z in seq]
    return dict(routes=[dict(name=k,points=points(seq)) for k,seq in ROUTES.items()],
                walls=[dict(x=x,z=z,u=u,v=v) for x,z,u,v in lab.WALLS],
                radius=lab.RADIUS,extra=lab.CLEAR-lab.RADIUS,width=lab.WIDTH,height=lab.HEIGHT)


def feature(kind,a,b=None,tint=MINT,*,index=0,w=0,group=0):
    x,z = a
    u,v = b if b is not None else a
    return dict(kind=kind,x=x,z=z,u=u,v=v,tint=tint,index=index,w=w,group=group)


def path(out,route,tint,length=None,thick=1.04):
    left = LENGTH[route] if length is None else length
    group = list(ROUTES).index(route)+1
    seq = ROUTES[route]
    for j,(a,b) in enumerate(zip(seq,seq[1:])):
        if left<.00001:
            return
        d = dist(a,b)
        q = lerp(a,b,min(left/d,1))
        out.append(feature('trail',a,q,tint,index=j,w=thick,group=group))
        left-=d


def rectangles(items,mesh,count):
    for j,(x,z,u,v) in enumerate(mesh['rects'][:count]):
        items.append(feature('room',(x,z),(u,v),BLUE if j%2 else TEAL,index=j))


def gates(items,mesh,count):
    for j,(x,l,h) in enumerate(mesh['gates'][:count]):
        items.append(feature('gate',(x,l),(x,h),GOLD,index=j,w=.77))


def cells(items,n,seen):
    visited = {p:j+1 for j,p in enumerate(GRID['lookedAt'][:seen])}
    for j,p in enumerate(GRID['tiles'][:n]):
        tint = GOLD if visited.get(p)==seen and seen else BLUE if p in visited else DIM
        items.append(feature('tile',p,tint=tint,index=j,group=visited.get(p,0)))


def turns(out,k,pct):
    seq = ROUTES[k]
    total = 0
    for j,(a,p,b) in enumerate(zip(seq,seq[1:],seq[2:])):
        h = toward(a,p)
        change = delta(h,toward(p,b))
        if abs(change)<.001:
            continue
        if total>=pct:
            break
        out.append(feature('turn',p,(h,change),BLUE if k=='grid' else MINT,index=j,w=5.4))
        total+=1


def scene(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Bad 123 cue or tick')
    view = VIEWS[i]
    u = tick/60
    s = dict(id=i,tick=tick,view=view,route='grid',arc=0,heading=90,speed=0,rate=0,
             phase='diagram',clock=0,spin=(i*139+tick*6)%360,section=0,gap=0,state='none',
             lo=0,hi=0,reveal=0,seen=0,g=0,h=0,margin=0,items=[])
    out = s['items']
    focus,width,pitch = A,29,57
    auto = False
    def move(name,arc):
        nonlocal auto
        s.update(route=name,arc=arc,heading=at(name,arc)[1])
        auto = True

    if view==1:
        if i==6:
            focus,width = lerp((39,25),(91,55),u),96
        if i==7:
            focus,width = B,32
            out.append(feature('mark',B,tint=GOLD,w=6+u*3))
    if view in (2,3,4):
        seen = {10:2,11:2,12:2+round(u*16),13:18+round(u*47)}.get(i,0)
        count = round(u*92) if i==8 else 92
        cells(out,count,seen)
        s.update(seen=seen,reveal=count)
        if view==2:
            focus,width,pitch = (49,46),89,88
        if view==3:
            s['g'],s['h'] = COST[seen-1]
            p = GRID['lookedAt'][seen-1]
            focus,width,pitch = p,53,82
            out.append(feature('mark',p,tint=GOLD,w=4.4))
            if i in (10,11):
                path(out,'grid',MINT,10)
                if i==11:
                    out.extend([feature('dash',p,(15,65),IVORY,w=.68),
                                feature('dash',(15,65),B,IVORY,w=.68)])
        if view==4:
            for j,p in enumerate(((15,25),(15,5),(5,15),(25,15))):
                if i==14 and j>=2:
                    break
                if i<=15:
                    out.append(feature('arrow',A,p,MINT,w=.86))
            if i>=16:
                arc = (120*u if i==16 else 120+100*u)
                move('grid',arc)
                path(out,'grid',BLUE)
                path(out,'grid',MINT,arc,.69)
                if i==17:
                    turns(out,'grid',5)
            width,pitch = 47,72
    if view==5:
        move('direct',dist(A,(27,15+12*5/11))*(u if i==18 else 1))
        out.append(feature('dash',A,B,RED,w=.87))
        out.append(feature('contact',(30,15+15*5/11),tint=RED,w=1.16))
        if i>=19:
            out.append(feature('gauge',(27,15+12*5/11),(30,15+12*5/11),GOLD,w=.41))
        auto = False
        focus,width,pitch = (28,21),29,90
    if 6<=view<=12:
        focus,width,pitch = (36,56),92,88
        if i in (21,28):
            cells(out,92,65 if i==28 else 0)
            s['seen']=65 if i==28 else 0
        else:
            n = round(u*5) if i==22 else 5
            rectangles(out,POINT,n)
            s['reveal']=n
        if i>=25 and i!=28:
            n = {25:1,26:1+round(4*u),27:5,29:5,30:5}.get(i,0)
            s['seen']=n
            centres = []
            for j,(x,z,a,b) in enumerate(POINT['rects'][:n]):
                centre = ((x+a)*.5,(z+b)*.5)
                # A connection passes through the common edge. Joining the
                # centroids directly would run through a corner of a crate.
                if centres:
                    gate = MID[j]
                    out.append(feature('ray',centres[-1],gate,MINT,w=.94,index=j))
                    out.append(feature('ray',gate,centre,MINT,w=.94,index=j))
                centres.append(centre)
                out.append(feature('node',centre,tint=GOLD,index=j,w=2.7))
            if n:
                focus,width,pitch = (70,40),184,75
        if i>=26 and i!=28:
            gates(out,POINT,round(u*4) if i==26 else 4)
        if view==8:
            if i!=30:
                focus,width,pitch = (30,64),74,90
            if i>=31:
                p = (30,65 if i==31 else 53+24*u)
                out.append(feature('mark',p,tint=IVORY,w=2.1))
        if view==9:
            path(out,'middle',GOLD,LENGTH['middle']*(u if i==33 else 1))
            for j,p in enumerate(MID[1:-1]):
                out.append(feature('node',p,tint=IVORY,w=1.54,index=j))
            move('middle',LENGTH['middle']*(u if i==34 else int(i==35)))
            width,pitch = 83,74
        if 36<=i<=43:
            s.update(aperture(i,tick))
            focus,width,pitch = (37,64),84,90
            if i==43:
                path(out,'point',MINT,dist(A,(30,50))*u)
                out.append(feature('mark',(30,50),tint=GOLD,w=2.14))
        if i in (44,45):
            focus,width,pitch = (46,50),103,90
            first = dist(A,(30,50))
            arc = first+u*20 if i==44 else first+20+u*(LENGTH['point']-first-20)
            path(out,'point',MINT,arc)
            if i==44:
                s.update(state='pivot',section=50,lo=0,hi=1.5,gap=30)
            for p in POINT['path'][1:-1]:
                if p[0]<=at('point',arc)[0][0]+.0001:
                    out.append(feature('node',p,tint=GOLD,w=1.36))
    if view==13:
        first = dist(A,(27,43))
        corner = dist(A,(30,50))
        arc = first*u if i==46 else first+(corner-first)*u if i==47 else corner
        move('point',arc)
        path(out,'point',IVORY)
        auto = i==46
        focus,width,pitch = (29,47),30,90
        out.append(feature('mark',(30,50),tint=GOLD,w=1.08))
    if view in (14,15,17):
        if view==14:
            margin = {49:0,50:0,51:4*u,52:4}[i]
            focus,width,pitch = (40,53),25 if i<=50 else 64,90
        else:
            margin = 0 if i==64 else 4*u if i==65 else 4
            focus,width,pitch = (40,53),62,84
        s['margin']=margin
        if margin:
            out.append(feature('padding',(0,0),tint=GOLD,w=margin))
        if i in (52,53,64,66):
            m = POINT if i==64 else SAFE
            rectangles(out,m,5)
            gates(out,m,4)
        first = dist(A,(26,54))
        if view==14:
            move('safe',first+14)
            auto = False
        if view==15:
            arc = (first+6)*u if i==53 else first+6+8*u if i==54 else first+14
            move('safe',arc)
            path(out,'safe',MINT,LENGTH['safe']*u if i==53 else None)
            width,pitch = (29,90) if i>=54 else (54,78)
        if i in (49,50,54,55):
            pos = at(s['route'],s['arc'])[0]
            out.append(feature('gauge',pos,(pos[0],51),GOLD,w=.34))
            if i!=49:
                out.append(feature('gauge',(pos[0],51),(pos[0],50),MINT,w=.34))
        if view==17:
            move('safe',0)
            if i>=66:
                path(out,'safe',MINT,LENGTH['safe']*u if i==66 else None)
            if i>=67:
                boundary = PHASES[1]['begin']
                time = round(boundary*u) if i==67 else drive_tick(tick)
                s.update(motion(time))
                s['spin']=time*4%360
            width,pitch = 34,64
    if view==16:
        path(out,'grid',BLUE,LENGTH['grid']*u if i==56 else None)
        if i>=57:
            path(out,'safe',MINT,LENGTH['safe']*u if i==57 else None)
        if i>=58:
            turns(out,'grid',round(5*u) if i==58 else 5)
        if i>=59:
            turns(out,'safe',round(4*u) if i==59 else 4)
        move('safe' if i>=57 else 'grid',LENGTH['safe' if i>=57 else 'grid']*(u if i<=57 else 1))
        auto = False
        focus,width,pitch = (70,40),183,69
    pos,_ = at(s['route'],s['arc'])
    q,distance = point_gap(pos)
    if auto:
        focus = pos
    if view in (5,13,14,15):
        s['spin']=0
    s.update(x=pos[0],z=pos[1],nearX=q[0],nearZ=q[1],distance=distance,fx=focus[0],fz=focus[1],
             width=width,pitch=pitch,cutaway=view in (5,13,14,15),brush=view in (1,4,5,9,13,14,15,16,17))
    return s


EXTRA = {9:(1,),12:(15,45),13:(13,37,59),16:(20,21,50),17:(6,12,13,29,30),
         18:(57,),26:(16,44),32:(15,45),39:(15,45),41:(55,),42:(9,10,11,15),
         43:(50,),45:(18,36,53),46:(58,59),47:(1,57),51:(45,),53:(55,),54:(5,),67:(54,59)}


def pilot():
    start,end = PHASES[1]['begin'],PHASES[-1]['end']
    for i in VIEWS:
        times = {0,30,60,*EXTRA.get(i,())}
        if i==68:
            for phase in PHASES[1:]:
                for t in (phase['begin'],(phase['begin']+phase['end'])/2,phase['end']):
                    times.add(round(60*(t-start)/(end-start)))
        for t in sorted(times):
            yield scene(i,t)
