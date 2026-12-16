"""A common direction map, one-way reservations, and a route invalidated by a closed gate."""
from math import sqrt,sin,cos,radians,floor,pi
from field086 import Yard,field,search,follow,GOAL,START,GATE,SHIFT
from parade086 import convoy,turns,step,facing,ease
SCENES=[[2,3],[4,4],[5,6],[7,8],[10,11],[12,13],[14,15],[16,17],[18,19],[20,21],[22,23],[24,24],[25,26],[28,30],[31,33],[34,35],[36,37],[38,40],[42,43],[44,45],[46,47],[48,49],[51,51],[52,53],[54,55],[56,57],[58,59],[60,62],[64,65],[66,68],[69,70],[71,72],[73,73],[74,75]]
VIEWS={i:j for j,(a,b) in enumerate(SCENES,1) for i in range(a,b+1)}
TICKS={i:{2:60,4:60,15:60,20:60,22:60,24:90,25:96,26:96,28:60,29:60,30:60,33:72,
           35:72,37:60,39:72,40:72,53:60,55:60,56:60,58:72,59:90,60:60,62:60,
           73:72,74:120,75:120}.get(i,36) for i in VIEWS}
ENDS={b for a,b in SCENES}
YARD=Yard()
CLOSED=Yard(walls=YARD.walls|{GATE})
DIRECTIONS,ARROWS,ORDER=field(YARD)
REMAIN,REVISED,NEW_ORDER=field(CLOSED)
PATH=follow(YARD,ARROWS,START)
NEW_PATH=follow(YARD,ARROWS,SHIFT)
HISTORY=turns()
SEARCHES=[search(YARD,p,GOAL)[1] for p in convoy()]
RADIUS=.34896464645864617
SIZE=.15
BLUE,GOLD,RED,GREEN,WHITE,SLATE,TEAL,BROWN=range(8)


def mix(a,b,t):
    return a+(b-a)*t

def lerp(p,q,t):
    return tuple(mix(a,b,t) for a,b in zip(p,q,strict=True))

def travel(path,progress):
    u=max(0,min(len(path)-1,progress))
    j=min(len(path)-2,int(u))
    p,q=path[j:j+2]
    last=facing(path[j-1],p) if j else facing(p,q)
    return step(p,q,last,u-j,j,RADIUS*SIZE)

def fleet(t):
    t=max(0,min(t,len(HISTORY)-1))
    j=min(int(t),len(HISTORY)-2)
    for key,p in HISTORY[j].items():
        if key not in HISTORY[j+1]:
            continue
        q=HISTORY[j+1][key]
        prior=[a[key] for a in HISTORY[:j] if a[key]!=p]
        yaw=facing(prior[-1],p) if prior else facing(p,ARROWS[p])
        covered=DIRECTIONS[HISTORY[0][key]]-DIRECTIONS[p]
        yield key,step(p,q,yaw,t-j,covered,RADIUS*SIZE)

def pose(i,tick):
    v=VIEWS[i]
    if not 0<=tick<=TICKS[i]:
        raise ValueError("Tick outside scene")
    first,end=SCENES[v-1]
    u=tick/TICKS[i]
    p=(i-first+u)/(end-first+1)
    t=ease(u)
    focus=(6,4)
    scale=67
    pitch=67
    yaw=0
    stepno=active=checks=0
    nearest=0.
    marks=[];carts=[];arrows=[];tiles=[];lines=[];bars=[];points=[]
    closed=False
    grid=True
    barn=True
    def mark(at,y=.095):
        marks.extend([at[0],y,at[1]])
    def arrow(a,b,c=BLUE,k=1):
        arrows.extend([*a,*b,c,k])
    def tile(at,color=TEAL,num=-1):
        tiles.extend([*at,color,num])
    def line(a,b,c=GOLD,w=.034,y=.07):
        if a!=b:lines.extend([*a,*b,c,w,y])
    def dot(at,c=GOLD,r=.17):
        points.extend([*at,c,r])
    def push(state,c=GOLD,size=SIZE):
        carts.extend([*state,c,size])
    def show_arrows(sequence):
        for a in sequence:
            if a in ARROWS:arrow(a,ARROWS[a],GOLD if a in PATH else BLUE)
    def show_cart_run(clock):
        for k,s in fleet(clock):
            push(s,GOLD if k in (0,12,18) else BLUE)
    def trail(path,dist):
        last=path[0]
        for j,q in enumerate(path[1:]):
            if j>=dist:break
            line(last,lerp(last,q,min(1,dist-j)),GOLD,.052)
            last=q

    if v in (1,2):
        grid=False
        zoom=ease((p-.12)*1.23) if v==1 else 1
        scale=mix(645,69,zoom)
        focus=lerp((3,5.18),(5.7,4),zoom)
        pitch=mix(26,61,zoom);yaw=mix(-22,0,zoom)
        for k,(x,z) in enumerate(convoy()):
            push((x-.22*(1-zoom),z,90,zoom*.22/(SIZE*RADIUS)*180/pi),GOLD if k==18 else BLUE)
        mark((3,5),.13)
        if v==2:
            focus=lerp((5.7,4),(7.2,5),t);scale=69+19*t
            dot(GOAL,GOLD,.38);mark(GOAL)
            line((10,6),(10,6.8),GOLD,.08,.15)
    elif v==3:
        for x,z in ORDER[:round(109*ease(2*p))]:
            tile((x,z))
        focus=lerp((6,4),(3,5),ease(p*1.2));scale=66+77*ease(p*1.2)
        at=(3,5)
        push((*at,90,0),GOLD,.235);mark(at)
        if i==6:
            for near in YARD.near(at):
                arrow(lerp(at,near,.6),near,WHITE,.4+.6*t)
    elif v==4:
        focus=(7.5,6);scale=141-12*p;pitch=58
        push((*START,90,0),GOLD,.225)
        mark(START);mark(GOAL)
        line((5.28,6),lerp((5.28,6),(5.9,6),ease(p*2)),RED,.05,.10)
        if i==8:
            line((5.73,5.78),(6.17,6.22),RED,.05,.55)
            line((5.73,6.22),(6.17,5.78),RED,.05,.55)
    elif 5<=v<=7:
        count={10:0,11:1,12:1+round(t*4),13:5+round(t*8),
               14:13+round(t*41),15:54+round(t*55)}[i]
        stepno=count
        factor=ease((p if v==7 else 0))
        pitch=76
        scale=144-77*factor
        focus=lerp((10,6),(6,4),factor)
        barn=i==10
        for at in ORDER[:count]:
            value=DIRECTIONS[at]
            tile(at,GOLD if not value else BLUE if value%2 else GREEN,value)
        mark(GOAL)
        if count:active=DIRECTIONS[ORDER[count-1]]
    elif 8<=v<=10:
        barn=False
        pitch=79
        factor=ease(p*1.4) if v==10 else 0
        focus=lerp((5,5.5),(6,4),factor)
        scale=mix(196,67,factor)
        n=round(108*ease(2*p)) if v==10 else 0
        stepno=n if v==10 else DIRECTIONS[START]
        done=set(ORDER[1:1+n])
        if v==9:done.add(START)
        for at in ORDER:
            hi=at in PATH[:2]
            color=GOLD if at==GOAL or at==START else GREEN if hi else BLUE
            tile(at,color,-1 if at in done or (v==10 and i==21 and at==GOAL)else DIRECTIONS[at])
        if v==9:arrow(START,PATH[1],WHITE,.2+.8*ease(2*p))
        if v==10:show_arrows(ORDER[1:1+n])
        mark(START);mark(PATH[1])
    elif 11<=v<=13:
        travelstep={22:t,23:1,24:1+4*t,25:5+5*t,26:10+5*t}[i]
        state=travel(PATH,travelstep)
        here=state[:2]
        stepno=floor(travelstep)
        nearest=round(sum((a-b)**2 for a,b in zip(here,GOAL))**.5,7)
        focus=lerp(here,GOAL,.5) if v==11 else here
        scale=138 if v==11 else 129
        pitch=57 if v==11 else 69
        show_arrows(PATH)
        trail(PATH,stepno)
        push(state,GOLD,.21);mark(here,.12)
        if v==11:
            line((5.3,6),GOAL,SLATE,.018,.51)
            line(lerp(here,GOAL,.073),GOAL,RED,.046,.54)
            mark(GOAL)
        if v==12:dot(GATE,GREEN,.29)
    elif v in (14,18,34):
        clock={14:7*p,18:32*p,34:32*p}[v]
        stepno=int(clock)
        show_arrows(ORDER)
        show_cart_run(clock)
        active=len(carts)//6
        checks=sum(1 for a,b in zip(HISTORY,HISTORY[1:stepno+1]) for k,q in b.items() if a[k]!=q)
        mark(GATE);mark(GOAL)
    elif v in (15,16,17):
        barn=False
        if v<=16:
            run={31:0,32:t,33:1+t,34:2+8*t,35:10+10*t}[i]
            k=max(0,min(19,int(run-1e-8)))
            seq=SEARCHES[k]
            count=round((run-k)*len(seq))
            stepno=sum(len(row)for row in SEARCHES[:k])+count
            active=k+1;start=convoy()[k]
        else:
            seq=ORDER;count=round(109*p);stepno=count;start=GOAL
        for at in seq[:count]:tile(at,TEAL if at!=start else GOLD)
        if v<=16:push((*start,90,0))
        dot(start);dot(GOAL,WHITE)
        mark(start);mark(GOAL)
    elif v in (19,20,21,22):
        grid=False;barn=False
        pitch=33;scale=107;focus=(6,5.35)
        data=(.247,.376,1.11) if v!=22 else (.008,.044,.561)
        for j,x in enumerate((3.4,6,8.6)):
            if v<21:
                height=.29+(.72 if j==min(2,int(p*3))and v==20 else .08)
            else:
                height=4.7*data[j]/data[-1]*ease(p*2.2-.28*j)
            bars.extend((x,3.,height,BLUE if v!=22 else GOLD))
            mark((x,3),height+.03)
        nearest=data[-1]/data[0] if v>=21 else 0
    elif v in (23,24,25):
        focus=(4.64,4.6);scale=219-30*p;pitch=61
        for key in (12,17):
            a=HISTORY[0][key];b=ARROWS[a]
            arrow(lerp(a,b,.53),b,WHITE,.55)
            mark(a)
        tile((5,4),RED if v==23 else GREEN)
        mark((5,4))
        period=0 if v==23 else ease(1.85*p) if v==24 else 1+4*ease(p)
        for key,s in fleet(period):
            if key in (12,17) or (v==25 and key in (8,4,0)):
                push(s,GOLD if key==17 else BLUE,.20)
        stepno=int(period)
    elif v in (26,27):
        show_arrows(ORDER)
        if v==26:
            at=lerp((5,3),SHIFT,ease(2*p))
            focus=(4,3);scale=184
            line((5,3),at,RED,.05)
            push((*at,180,0))
        else:
            q=(len(NEW_PATH)-1)*p
            state=travel(NEW_PATH,q)
            at=state[:2]
            focus=lerp(at,(6,4),.35);scale=107
            trail(NEW_PATH,int(q));push(state)
            stepno=floor(q)
        mark(at)
    elif v==28:
        closed=i>=61 or u>=.6
        factor=1-t if i==62 else t if i==60 else 1
        focus=lerp((6,4),(6,1),factor)
        scale=67+106*factor
        if i==62:
            show_arrows(NEW_ORDER)
            active=len(REMAIN)
        else:
            show_arrows([cell for cell in ORDER if cell not in (GATE,(5,1))])
            active=len(ORDER)
            arrow((5.45,1),GATE,WHITE if closed else GOLD,.65)
        push((5,1,90,0))
        mark((5,1));mark(GATE)
    elif 29<=v<=31:
        start=(9,6)
        factor=ease(2*p) if v==29 else 1-ease(2*p) if v==31 else 1
        focus=lerp((6,4),(9.5,6),factor);scale=67+155*factor
        if v==29 and i==64:
            for j,state in fleet(0):
                if (j+1)/20>u:push(state,BLUE)
        if v==30:
            steps=search(YARD,start,GOAL)[1]
            stepno=1 if i==66 else 2
            for cell in steps[:stepno]:tile(cell,GREEN)
            if stepno==2:arrow((9.52,6),GOAL,GOLD,.57)
        if v==31:
            stepno=round(109*ease(p*1.65))
            for cell in ORDER[:stepno]:tile(cell,TEAL)
        push((*start,90,0),GOLD,.22)
        mark(start);mark(GOAL)
    elif v in (32,33):
        show_cart_run(0);active=len(carts)//6
        if v==32:
            for k,at in enumerate(convoy()):
                line(at,lerp(at,GOAL,ease(2*p-k*.04)),TEAL,.012)
            mark(GOAL)
        else:
            k=sin(p*pi)**2
            focus=lerp((6,4),(6,1),k)
            scale=67+117*k
            tile(GATE,GREEN);arrow((5,1),GATE)
            mark(GATE)
    else:
        raise ValueError(v)
    # Never place a bright field arrow directly below a rolling wheel.
    if carts and arrows:
        centres=[carts[j:j+2] for j in range(0,len(carts),6)]
        arrows=[q for j in range(0,len(arrows),6)
                if all((arrows[j]-x)**2+(arrows[j+1]-z)**2>.42**2 for x,z in centres)
                for q in arrows[j:j+6]]
    return dict(id=i,tick=tick,view=v,step=stepno,active=active,checks=checks,nearest=nearest,
                progress=p,pitch=pitch,yaw=yaw,scale=scale,cx=focus[0],cz=focus[1],cy=.12,
                closed=closed,grid=grid,barn=barn,marks=marks,carts=carts,arrows=arrows,
                tiles=tiles,lines=lines,bars=bars,points=points)


def project(s,point):
    x,y,z=point
    x-=s['cx'];z-=s['cz'];y-=s['cy']
    pitch,yaw=radians(s['pitch']),radians(s['yaw'])
    dx=x*cos(yaw)-z*sin(yaw)
    dy=y*cos(pitch)+(x*sin(yaw)+z*cos(yaw))*sin(pitch)
    return 540+dx*s['scale'],535-dy*s['scale']


def testposes():
    for i,last in TICKS.items():
        for t in sorted({0,last//4,last//2,3*last//4,last}):
            yield pose(i,t)
