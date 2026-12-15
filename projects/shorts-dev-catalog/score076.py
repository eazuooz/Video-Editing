"""One yellow duck, from a fixed curve to the shared pond, then a reserved slot."""
from math import cos,sin,radians,pi,hypot
import flock076 as sim
import pond076 as path
from pond076 import add,clamp,ease,walk,heading

SCENES=[[3,6],[7,10],[11,15],[16,18],[21,24],[25,29],[30,32],[35,39],[40,42],[43,46],[49,51],[52,55],[56,58],[59,62],[63,66],[69,72],[73,75],[76,79],[80,82],[85,88],[89,92]]
VIEWS={i:v for v,(a,b)in enumerate(SCENES,1) for i in range(a,b+1)}
ENDS={b for a,b in SCENES}
SHORT={3,6,7,9,11,13,16,18,22,23,25,26,30,32,35,36,37,38,41,42,43,44,50,52,53,54,56,57,59,60,61,64,65,69,70,72,73,74,77,80,82,85,87,89,91}
LONG={4,8,15,29,39,40,45,46,58,66,75,79,86,88,92}
TICKS={i:(90 if i in LONG else 30 if i in SHORT else 60)for i in VIEWS}
DIRECTIONS=dict(path.arrows())
GROUP=[(1.25+x*1.1,1.45+z*2.55)for z in range(3)for x in range(6)]

def lens(i):
    v=VIEWS[i]
    # centre x,z, tilt, yaw, pixels / unit, vertical focus
    if v in (1,5,6,19,20,21) and i not in (3,4):
        return 4.,6.95,51.,-9.,161.,.37
    if v==1 and i==3:return 4.,4.,49.,-10.,86.,.14
    if v in (2,3):return 4.,4.,53.,0.,127.,.33
    if v==4:return 4.,6.,66.,0.,117.,.28
    if v in (7,8,9,10) or i in (78,79):return 4.,4.,78.,0.,78.,.12
    if v==11:return 4.,2.34,42.,-28.,224.,.45
    if v in (12,13,14,15):return 4.76,2.1,62.,0.,145.,.34
    return 4.,-3.,54.,-5.,106.,.14

def pose(i,tick):
    if i not in TICKS or not 0<=tick<=TICKS[i]:raise ValueError((i,tick))
    v=VIEWS[i]; t=tick/TICKS[i];u=ease(t)
    ox,oz,pitch,camera_yaw,scale,focus=lens(i)
    things=[];lines=[];marks=[];stats=[];flags=0
    def point(p,y):return (p[0]-ox,y,p[1]-oz)
    def at(p,y=.15):marks.extend(point(p,y))
    def obj(form,p,y,w,h,d,tint,angle=0.):
        things.extend((*point(p,y),w,h,d,angle,tint,form))
    def block(p,w,d,y,h,tint):obj(-1,p,y,w,h,d,tint)
    def rod(a,b,col=1,rad=.025,y=.06):
        if a!=b:lines.extend((*point(a,y),*point(b,y),col,rad))
    def route(ps,col=1,rad=.025,y=.06):
        for a,b in zip(ps,ps[1:]):rod(a,b,col,rad,y)
    def ring(p,r,col=1,width=.023,y=.055,ratio=1.):
        route([add(p,(cos(k*pi/16),ratio*sin(k*pi/16)),r)for k in range(33)],col,width,y)
    def arrow(a,b,col=1,width=.025,y=.06):
        dx,dz=sim.difference(b,a)
        length=hypot(dx,dz)
        if length<.001:return
        rod(a,b,col,width,y)
        f=min(length*.38,width*6)/length
        for side in (-.7,.7):
            rod(b,add(b,(-dx+side*dz,-dz-side*dx),f),col,width,y)
    def duck(p,yaw=0.,main=False,size=.88,phase=0.,flap=0.,mark=True):
        ripple=sin(2*pi*(phase+t))
        low=-size*(.212+.016*ripple)
        obj(5 if main else 6,p,low,size,flap,cos(4*pi*t),7 if main else 9,yaw)
        if main:ring(p,.53*size,7,.016*size,.038)
        if mark:at(p,low+.4*size)
    def slots(left=True,right=True):
        for k,p in enumerate(sim.BERTHS):
            busy=(left,right)[k]
            ring(p,.49,3 if busy else 6,.045)
            if busy:duck(p,180.,size=.8,phase=.25*k)
            else:at(p)
    def bridge():
        obj(2,(4.,9.28),-.23,4.75,1.05,1.42,8,90)
        for x in (1.22,6.78):obj(3,(x,9.),-.12,1.12,.82,.65,0)
    def distance_grid(blocked=True,reveal=-1):
        for p in sorted(sim.CELLS):
            if blocked and p in sim.ISLAND:
                block(p,.999,.96,.0,.26,18)
                block(p,.84,.71,.26,.11,4)
            else:
                lit=path.FLOW.get(p,999)<=reveal
                block(p,.95,.95,-.021,.028,17 if lit else (14,15)[sum(p)%2])
        ring(sim.GOAL,.35,6,.051)
        at(sim.GOAL);at(sim.START)
    block((ox,oz),19.,17.,-.06,.05,14)
    if i==3:
        distance_grid()
        for j in range(4):
            pos,angle=walk(path.WAY,j+u)
            duck(pos,angle,j==3,.735,.21*j)
        bridge()
        stats=[4,2]
    elif i==4 or v in (16,17) or i in (76,77):
        for lane in path.LANES:
            end=clamp(3.*u-abs(lane)) if i==72 else 1.
            points=[sim.curve(lane,end*k/36) for k in range(37)]
            route(points,1 if lane else 6,.04)
            at(points[-1])
        first={4:.63+.37*u,69:.65+.27*u,70:.95,71:.95,72:-1.,
               73:.3*u,74:.3+.28*u,75:.58+.42*u,76:.66+.23*u,77:.89+.11*u}[i]
        count=0
        for row,lane,pos,angle in path.entries(first):
            if i in (73,74) and lane!=0:continue
            duck(pos,angle,row==0 and lane==0,.78,.16*row)
            count+=1
        stats=[3,count,first]
    elif v in (2,3):
        if v==2:
            k=min(17,int(t*18)) if i==10 else 0
            count=int(17*u) if i==8 else 0 if i==7 else 17
            for j,p in enumerate(GROUP):duck(p,160+10*sin(t*pi+j),j==k,.97,j*.3)
            for j in [j for j in range(18) if j!=k][:count]:
                rod(GROUP[k],GROUP[j],7,.013,.04)
            stats=[18,k,count,(k+1)*count]
        else:
            for j,x in enumerate((2.22,4.,5.78)):
                duck((x,5.13),163.+j*17,j==0,1.6,j*.17,abs(sin(2*pi*u)))
            n={11:0,12:0,13:0,14:1,15:5}[i]
            for j in range(5):
                p=(1.44+1.28*j,2.75)
                block(p,1.14,1.,0.,.095,4)
                a=clamp((n-(0 if i==14 else 1))*u+(0 if i!=15 else 1)-j)
                if a>0:block(p,1.14,1.,.095,.38*a,7 if not j else 1)
                at(p)
            stats=[5000,200,1000//200,n]
    elif v==4:
        ring((4,6),2.,1,.047)
        for j,p in enumerate(((2.7,6.1),(4.38,7.1),(5.,5.),(6.9,6.))):
            duck(p,175.,j==2,.92,j*.23)
        bridge()
        stats=[100,20]
    elif v in (1,5,6,19,20,21):
        bridge()
        for x in range(2,7):
            for z in range(5,9):block((x,z),.963,.963,-.025,.033,15 if (x+z)%2 else 14)
        if v==5:
            from_pos=((3,6.45),(5,6.45))
            for k,p in enumerate(sim.BERTHS):
                ring(p,.49,6,.04)
                b=u if i==24 else 0.
                if i>=23:arrow(from_pos[k],p,6,.038)
                duck((p[0],6.45+1.55*b),0.,False,.8,k*.38)
            duck(path.WAIT,0.,True)
            stats=[3,2,int(i>=23)*2]
        elif v==6:
            slots(False,True)
            for p,g,h,f in path.candidates():
                if 26<=i<=28:
                    block(p,.89,.89,.02,.025,17 if f==3 else 4)
                    at(p)
            if i==29:route(path.DOCK,6,.045)
            pos,angle=walk(path.DOCK,3.*u if i==29 else 0.)
            duck(pos,angle,True)
            stats=[g for _,_,_,g in path.candidates()]
        else:
            release=i in (85,86,87,88,91,92)
            slots(not release,True)
            if i in (85,91):
                duck((3-1.83*u,8.-.32*u),-100.,False,.8,mark=False)
            if i in (86,87,88,92):
                route(path.DOCK,6,.045)
                steps=3.*u if i in (87,92) else 3. if i==88 else 0.
                if i==87:
                    # Give each spoken step its own start and stop.
                    part=min(2,int(3*t))
                    steps=part+ease(3*t-part)
                pos,angle=walk(path.DOCK,steps)
            else:
                turns=0. if i in (85,91) else u
                pos,angle=path.circling(turns)
            duck(pos,angle,True,.89,.1,abs(sin(2*pi*t)) if i==88 else 0.)
            stats=[int(release),path.RUN['move'][2] if i in (86,87,88,92) else 0,*pos]
    elif v in (7,8,9,10) or i in (78,79):
        reveal={36:0,37:1,38:2+int(u),39:3+int(13*u)}.get(i,16 if v==9 else -1)
        distance_grid(i!=43,reveal)
        at((2,4))
        if v in (7,9):
            count=round(72*u) if i==40 else 72
            arrows=sorted(DIRECTIONS,key=lambda p:(path.FLOW[p],p))
            for p in arrows[:count]:
                d=sim.difference(DIRECTIONS[p],p)
                arrow(add(p,d,-.25),add(p,d,.25),9,.029)
            if v==7:
                for j in range(3):
                    route0=sim.follow((4+j,0),path.FLOW)
                    pos,angle=walk(route0,min(len(route0)-1,2.+3.*u-.83*j))
                    duck(pos,angle,j==0,.79,j*.15)
            stats=[count,len(DIRECTIONS)]
        elif v==8:
            stats=[reveal,sum(k<=reveal for k in path.FLOW.values())]
        elif v==10:
            way=path.STRAIGHT if i in (43,44) else path.WAY
            if i in (43,44):
                route(way,3 if i==44 else 6,.053)
                steps=(8 if i==43 else 3)*u
            else:
                route(way,6,.052)
                steps=7*u if i==45 else 7+5*u
            p,ang=walk(way,steps)
            duck(p,ang,True,.86)
            stats=[len(way)-1,steps,*p]
        else:
            route(path.APPROACH,6,.049)
            steps=2*u if i==78 else 2+8*u
            p,ang=path.group_sample(steps)
            for j in range(1,4):
                if steps>=j-.4:
                    a,y=walk(path.APPROACH,max(0.,steps-j+.4))
                    if steps>j-.4:duck(a,y,False,.66*min(1.,(steps-j+.4)*2.),.24*j)
            if 1.05<steps<3.:
                size=.67*min(1.,(steps-1.05)*2.,(3.-steps)*2.)
                duck(sim.FOCUS[1],36.,False,size)
            duck(p,ang,True,.79)
            stats=[steps,*p]
    elif v==11:
        shift=ease((i-49+u)/3)
        gap=.44+.54*(1.-u) if i==49 else .44
        a=(4.-gap/2,1.53+1.64*shift)
        b=add(a,(gap,0.))
        arrow((2.9,1.5),(2.9,3.6),1,.057)
        duck(a,0.,True,1.21)
        duck(b,0.,False,1.21,.17)
        stats=[round(sim.dist(a,b),3)]
    elif v in (12,13,14,15):
        me=sim.FOCUS[0]
        a,b,c=sim.steer(0,sim.FOCUS,sim.HEADINGS)
        sum_v=sim.drift(0,sim.FOCUS,sim.HEADINGS)
        neighbours=next(sim.nearby(sim.FOCUS,2))[0]
        radius=2.*u if i==52 else 2.
        if radius>0:ring(me,radius,1,.034)
        if i>=53:
            for j in neighbours:ring(sim.FOCUS[j],.46,6,.018)
        if i in (56,57,58):arrow(me,add(me,a,2.45),3,.049,.34)
        if 59<=i<=62:
            for j in neighbours:arrow(sim.FOCUS[j],add(sim.FOCUS[j],sim.HEADINGS[j],.95),9,.024)
            if i==60:arrow(me,add(me,(.6,.8),1.58),6,.046,.27)
            if i>=61:
                centre=add(me,c)
                ring(centre,.151,7,.036,.32)
                if i==62:arrow(me,centre,7,.042,.27)
        if i in (63,64,65,66):
            arrow(me,add(me,(0.,1.6)),1,.04)
            if i in (63,64):
                for d,k in [(a,3),(b,6),(c,7)]:arrow(me,add(me,d,1.39),k,.036,.33)
            if i==66:arrow(me,add(me,sum_v,1.58),7,.041,.25)
        for j,p in enumerate(sim.FOCUS):
            yaw=heading(sim.HEADINGS[j])
            if not j:
                if i==58:p=add(me,a,1.31*u)
                if i==60:yaw=heading((.6,.8))*u
                if i==62:p=add(me,c,.32*u)
                if i==66:p=add(me,sum_v,1.52*u);yaw=heading(sum_v)
            duck(p,yaw,j==0,.729,j*.21)
        stats=[len(neighbours),*a,*b,*c,*sum_v]
    else:
        raise AssertionError((i,v))
    return dict(id=i,tick=tick,view=v,step=int(u*10),flags=flags,pitch=pitch,yaw=camera_yaw,focus=focus,scale=scale,
                progress=t,stats=stats,marks=marks,things=things,lines=lines,faces=[],offset=[ox,oz])

def testposes():
    for i,last in TICKS.items():
        delta=5 if i in LONG or i in (5,14,24,44,69,73,77,78,85,87) else 10
        for j in sorted(set(range(0,last+1,delta))|{last//2}):yield pose(i,j)
