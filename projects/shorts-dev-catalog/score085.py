"""Drive a Unity forest from checked point sets. All distances use trunk centres."""
from math import sin, cos, radians, floor, sqrt, pi, dist, hypot
from itertools import combinations
from orchard085 import Site, plant, scatter, distances

SCENES=[(2,4),(5,7),(9,11),(12,13),(14,15),(17,19),(20,21),(22,24),(25,26),(27,29),
        (30,31),(32,34),(35,36),(37,38),(40,41),(42,44),(45,46),(47,48),(49,50),
        (51,52),(53,54),(55,58),(59,61),(62,63),(64,65),(66,67),(69,70),(71,72),
        (73,75),(77,79),(80,81),(82,83),(84,86)]
VIEWS={i:v for v,(a,b) in enumerate(SCENES,1) for i in range(a,b+1)}
TICKS={i:{2:60,4:60,17:72,24:72,34:60,38:60,65:90,74:60,79:90,82:72}.get(i,36) for i in VIEWS}
ENDS={b for a,b in SCENES}
SITE=Site(9)
ISLAND=Site(24,9)
SPACED,LOG=plant(SITE,1,85)
FREE=scatter(SITE,59,85)
RACE,_=plant(ISLAND,1,85,limit=100)
RAW=scatter(ISLAND,100,85)
GAP=1/sqrt(2)
CLOSE=LOG[16]['calls'][1][0]
GOOD=LOG[16]['calls'][-1][0]
ORIGIN=SPACED[6]
NEIGHBOUR=SPACED[0]
CONFLICTS=[(a,b)for a,b in combinations(range(59),2) if dist(FREE[a],FREE[b])<1]
PAIRS=[distances(points,1)['closest'][1:] for points in (RAW,RACE)]
ROWS=[(.45+.90*(j%10),.75+1.5*(j//10)) for j in range(59)]
AQUA,GOLD,RED,MINT,WHITE,BLUE,FAINT,WOOD=range(8)

def ledger():
    live={0}
    n=1
    yield n,sorted(live)
    for row in LOG:
        if row['added'] is None:
            live.remove(row['parent'])
        else:
            live.add(row['added'])
            n+=1
        assert len(live)==row['active']
        yield n,sorted(live)

BOOK=list(ledger())

def mix(a,b,t):return a+(b-a)*t
def along(p,q,t):return tuple(mix(a,b,t)for a,b in zip(p,q,strict=True))
def clamp(t):return max(0.,min(1.,t))
def smooth(t):
    r=clamp(t)
    return r*r*(3-2*r)
def offset(p,x,z):return p[0]+x,p[1]+z

def pose(i,tick):
    if i not in TICKS or not 0<=tick<=TICKS[i]:
        raise ValueError('Outside the demonstration')
    v=VIEWS[i]
    t=tick/TICKS[i]
    u=smooth(t)
    a,b=SCENES[v-1]
    progress=(i-a+t)/(b-a+1)
    p=smooth(progress)
    # Geometry uses metres on the horizontal x,z plane.
    focus=(4.5,4.5)
    scale,pitch,yaw,centre=75,65,0,.35
    trees=[];dots=[];marks=[];paths=[];rings=[];ground=[]
    step=-1
    active=-1
    checks=0
    nearest=-1.
    def xyz(pt,y):return [pt[0],y,pt[1]]
    def floor_at(pt=(4.5,4.5),size=9,inner=0):ground.extend([*pt,size,inner])
    def plant_at(pos,j,height=1,color=-1):
        if height<=0:return
        length=(1.12+.11*(j*7%5))*height
        trees.extend([*pos,length,j%4,(137*j)%360,color])
    def forest(pts,count,height=1,skip=()):
        for j,pos in enumerate(pts[:count]):
            if j not in skip:plant_at(pos,j,height)
    def mark(pos,y=.075):marks.extend(xyz(pos,y))
    def disk(pos,r=.1,hue=GOLD,y=.065):
        dots.extend([*xyz(pos,y),hue,r])
    def edge(start,stop,hue=GOLD,r=.016,y=.04):
        if dist(start,stop)>1e-5:
            paths.append(dict(xyz=xyz(start,y)+xyz(stop,y),hue=hue,r=r))
    def circle(pos,r=1,hue=AQUA,extent=1,width=.015,y=.044):
        if extent>0:rings.extend([*pos,y,r,hue,extent,width])
    def twin(n,measure=0):
        for side,pts in [(-1,FREE),(1,SPACED)]:
            dx=side*5.24
            floor_at((dx,0))
            for j,pos in enumerate(pts[:n]):
                plant_at(offset(pos,dx-4.5,-4.5),j,.48 if measure else 1)
            if n:mark(offset(pts[0],dx-4.5,-4.5),.48)
        for j,k in CONFLICTS[:measure]:
            edge(offset(FREE[j],-9.74,-4.5),offset(FREE[k],-9.74,-4.5),RED,.056,.98)
    def racer(pts,n,side=0,marked=None):
        floor_at((12+side,12),24,9)
        for j,q in enumerate(pts[:n]):
            c=RED if marked and j in marked and pts is RAW else GOLD if marked and j in marked else MINT if pts is RACE else AQUA
            height=.065+.004*(j%5)
            if marked and j in marked:height=.117+.011*marked.index(j)
            disk(offset(q,side,0),.5,c,height)
    if v in (1,29):
        focus=(0,0)
        pitch=53+12*p if v==1 else 74+9*p
        scale=49
        if v==1:
            step=min(59,2+int(58*smooth(progress*1.18)))
            twin(step)
        else:
            step=0 if i==73 else int(56*u) if i==74 else 56
            twin(59,step)
        for side in (-5.24,5.24):mark((side,0))
    elif v in (2,3,4):
        floor_at()
        pair=FREE[24],FREE[58]
        centre_pair=along(*pair,.5)
        focus=centre_pair
        if v==2:
            pitch=49+38*p
            scale=155+137*p
            yaw=15-67*p
            centre=.64-.48*p
            forest(FREE,59,1-.83*p)
            for j,pt in enumerate(pair):
                if progress>.27+j*.22:
                    circle(pt,.132,AQUA if not j else GOLD,width=.018,y=1.6-1.31*p)
                mark(pt,1.6-1.31*p)
        if v==3:
            scale=215+79*p;pitch=77;yaw=-33
            forest(FREE,58,.24)
            h=1.30*(1-smooth((progress-.15)*2))
            disk(pair[1],.064,GOLD,h+.41)
            if i==11:plant_at(pair[1],58,.24*u)
            circle(pair[0],.09,AQUA,width=.012,y=.39)
            mark(pair[0],.39);mark(pair[1],h+.41)
        if v==4:
            empty=(6.3,5.4)
            focus=along(centre_pair,empty,smooth((progress-.36)/.48))
            pitch=78;scale=138
            forest(FREE,59,.53)
            target=centre_pair if i==12 else empty
            circle(target,.76 if i==12 else 1.22,RED if i==12 else GOLD,.4+.6*u,.028,.89 if i==12 else .06)
            mark(target)
    elif v==5:
        floor_at()
        pitch=78-35*p;yaw=12-12*p
        for j,(orig,row) in enumerate(zip(FREE,ROWS)):
            plant_at(along(orig,row,smooth(1.8*progress)),j,.83)
        for pos in (ROWS[22],ROWS[27]):mark(pos,.77)
    elif v==6:
        left,right=(3.7,4.5),(5.3,4.5)
        pitch=18+63*smooth((progress-.21)/.68)
        focus=(4.5,3.15+1.35*smooth(progress*3))
        scale=195+39*p
        centre=.78-.55*p
        floor_at()
        for j,pos in enumerate((left,right)):
            plant_at(pos,j,1-.52*p)
            mark(pos,.44)
            if i==19:circle(pos,.39,GOLD,u,.016,.06)
        for j in [22,23,26,27,32,37]:
            plant_at(offset(ROWS[j],0,3),j,1-smooth(progress*2))
    elif v in (7,8,9):
        first=(4.5,4.5)
        pitch=43+33*p if v==7 else 76
        centre=.25;scale=225;floor_at()
        plant_at(first,1,.65)
        mark(first,.12)
        angle=2*pi*u if i==24 else 0.
        extent=u if i==21 else 1.
        tip=offset(first,extent*cos(angle),extent*sin(angle))
        if i>20:
            edge(first,tip,GOLD,.022,.075)
            disk(tip,.054,WHITE,.08)
            mark(tip,.08)
        if i>=24:circle(first,1,AQUA,u if i==24 else 1,.018)
        if v==9:
            candidate=(4.96,5.04)if i==25 else(5.63,5.13)
            nearest=dist(candidate,first)
            disk(candidate,.092,RED if i==25 else MINT,.11+.35*(1-u))
            edge(first,candidate,RED if i==25 else MINT,.018,.082)
            if i==26:plant_at(candidate,2,u*.75)
            mark(candidate)
    elif v==10:
        floor_at()
        step=1+int(58*p)
        scale=75+6*p;pitch=71+9*p
        for j,pt in enumerate(SPACED[:step]):
            circle(pt,1,FAINT,1,.012)
            plant_at(pt,j,.42)
            disk(pt,.121,MINT,.77)
        mark(SPACED[0],.77);mark(SPACED[step-1],.77)
    elif 11<=v<=14:
        floor_at()
        n,_=BOOK[26]
        trials=LOG[26]['calls']
        first=trials[0][0]
        anchor=max(SPACED[:n],key=lambda q:dist(q,first))
        focus=(3.15,4.24)
        scale=82;pitch=76
        if v==11:
            plant_at(anchor,1,.6)
            circle(anchor)
            disk(first,.14,MINT,1.8-1.69*p)
            nearest=dist(first,anchor)
            mark(first);mark(anchor)
        else:
            if i==32:
                n=1+int((n-1)*u)
                pts=[anchor]+[q for q in SPACED[:24]if q!=anchor]
            else:pts=SPACED
            for j,q in enumerate(pts[:n]):
                plant_at(q,j,.3)
                circle(q,1,BLUE,width=.026)
            step=0 if i<34 else (int(6*u) if i==34 else 6 if v==13 else 6+int(23*p))
            candidate=trials[step][0]
            nearest=min(dist(q,candidate)for q in pts[:n])
            if v==13:
                checks=int(p*n)
                for q in pts[:checks]:
                    edge(q,candidate,RED if dist(q,candidate)<1 else GOLD,.024,.52)
            else:
                for q,_,_ in trials[:step]:disk(q,.105,RED,.48)
            disk(candidate,.16,RED if nearest<1 else MINT,.6)
            mark(candidate,.6)
    elif 15<=v<=24:
        floor_at()
        n,live=BOOK[16]
        step=1 if v<23 else 5
        candidate,why,near=LOG[16]['calls'][step]
        nearest=min(dist(q,candidate) for q in SPACED[:n])
        focus=(2.6,4.5)
        pitch=68+12*p
        scale=130
        if v==15:
            focus=along((3.8,4.5),focus,p)
            scale=77+50*p
            active=len(live)
        elif v==19:
            focus=(2.22,5.21);scale=235
        elif 20<=v<=23:
            pitch=87;scale=138;focus=(2.4,5.05)
        if v==21:
            focus=(2.5*GAP,7.5*GAP);scale=570
        if v!=21:
            for j,q in enumerate(SPACED[:n]):
                size=.50 if v<18 else .27
                plant_at(q,j,size)
                if v==15 and j in live:
                    disk(q,.14,GOLD if j==6 else MINT,1.0)
                if v>=20 and j in near:
                    disk(q,.065,MINT,.53)
            if v==24:
                plant_at(GOOD,15,.59)
                active=BOOK[17][1]
                for j in active:
                    if j!=15 or t>.38 or i==63:disk(SPACED[j],.14,MINT,1.05)
                active=len(active)
                circle(GOOD,1,GOLD,p)
                mark(GOOD,1.05)
        if 15<=v<=18:
            if v>=16:circle(ORIGIN,1,RED,u if i==42 else 1,.024)
            if i>=43:circle(ORIGIN,2,AQUA,u if i==43 else 1,.022)
            if i>=44:
                for k in range(12):
                    circle(ORIGIN,1.07+.077*k,FAINT,u if i==44 else 1,.022,.019)
            disk(ORIGIN,.11,GOLD,.96)
            mark(ORIGIN,.96)
        if 17<=v<=19 or v in (20,22,23):
            if 17<=v<=18:edge(ORIGIN,candidate,GOLD,.022,.6)
            if i in (48,49,50) or v==23:
                edge(NEIGHBOUR,candidate,RED if step==1 else MINT,.025,.62)
                mark(NEIGHBOUR,.62)
            if v==23 and i==61:plant_at(GOOD,15,.59*u)
            if i!=50 or t<.67:
                disk(candidate,.114,RED if i>=48 and step==1 else GOLD,.68)
            mark(candidate,.68)
        if 20<=v<=23:
            checks=len(near)
            gx,gz=[floor(x/GAP)for x in candidate]
            span=(int(13*u)if i==51 else 13)
            for j in range(span+1):
                for start,stop in (((j*GAP,0),(j*GAP,9)),((0,j*GAP),(9,j*GAP))):
                    edge(start,stop,BLUE,.008 if v==21 else .013)
            def square(x,z,count,hue,r=.018):
                lower=(x*GAP,z*GAP)
                size=GAP*count
                corners=[lower,offset(lower,size,0),offset(lower,size,size),offset(lower,0,size)]
                for j in range(4):edge(corners[j-1],corners[j],hue,r,.078)
            square(gx,gz,1,GOLD,.009 if v==21 else .022)
            corner=(gx*GAP,gz*GAP)
            if v==21:
                margin=.09*u if i==54 else 0.
                d=.5 if i==54 else .5*u
                left=offset(corner,margin,margin)
                right=offset(corner,(2*GAP*d)-margin,(2*GAP*d)-margin)
                edge(left,right,RED if i==54 else MINT,.01,.12)
                for pos in (left,right):
                    disk(pos,.028,WHITE,.13)
                    mark(pos,.13)
                nearest=dist(left,right)
            if v in (22,23):
                square(gx-2,gz-2,5,AQUA,.025)
                circle(candidate,1,WHITE,u if i==55 else 1)
                if i in (57,58):
                    square(gx+3,gz,1,RED)
                    left=offset(corner,GAP,.5*GAP)
                    right=offset(left,2*GAP*u if i==57 else 2*GAP,0)
                    edge(left,right,GOLD,.026,.78)
                    for pt in (left,right):
                        disk(pt,.07,GOLD,.78)
                        mark(pt,.78)
    elif v in (25,26,27,28):
        floor_at()
        step=(int(29*u) if i==65 else 29 if v==26 else 0)
        ix=26 if v<=26 else (113+int(3*p) if v==27 else (116+int(i==72 and u>.4)))
        if i==67 and t>.3:ix=27
        n,live=BOOK[ix]
        active=len(live)
        forest(SPACED,n,.47)
        for j in live:disk(SPACED[j],.153,MINT,.83)
        if v<=26:
            anchor=SPACED[8];focus=anchor;scale=132;pitch=76
            mark(anchor,.8)
            if ix==26:
                circle(anchor,1,FAINT);circle(anchor,2,WHITE)
                disk(anchor,.16,GOLD,.86)
            if i in (65,66):
                for point,_,_ in LOG[26]['calls'][:step+1]:
                    disk(point,.095,RED,.84)
                mark(point,.84)
            checks=0 if i==64 else 30 if i==67 else step+1
        else:
            focus=(4.5,4.5);scale=76;pitch=67+11*p
            if v==28:scale-=8*p
            mark(SPACED[44],.83)
            if active:circle(SPACED[live[-1]],.33,GOLD,width=.034,y=.82)
    else:
        scale=29;pitch=65+20*p
        focus=(12,12)
        if v==30:
            step=0 if i==77 else int(100*smooth((progress-1/3)*1.7))
            racer(RAW,step)
            mark((12,1.5));mark((12,22.5))
        elif v==33:
            if i==86:
                scale=49;focus=(0,0)
                twin(59,56)
            else:
                scale=19
                for pts,side in [(RAW,-13),(RACE,13)]:
                    racer(pts,100,side)
                    mark((12+side,12))
        else:
            pts=RAW if v==31 else RACE
            first,second=[pts[j] for j in PAIRS[v-31]]
            nearest=dist(first,second)
            focus=along((12,12),along(first,second,.5),smooth(progress*2.05))
            scale=29+164*smooth((progress-.39)*1.85)
            racer(pts,100,marked=PAIRS[v-31])
            if progress>.48:
                for pt in (first,second):
                    circle(pt,.486,WHITE if pt==first else RED if v==31 else GOLD,width=.014,y=.18)
                    mark(pt,.2)
                edge(first,second,WHITE,.012,.21)
            else:mark(focus)
    assert marks, (i,tick)
    return dict(id=i,tick=tick,view=v,pitch=pitch,yaw=yaw,scale=scale,cx=focus[0],cz=focus[1],cy=centre,
                progress=progress,marks=marks,trees=trees,dots=dots,ground=ground,rings=rings,lines=paths,
                step=step,active=active,checks=checks,nearest=nearest)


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
