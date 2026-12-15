"""Geometry for 074. Coordinates of the cut use table x,y and height z.
Only the display transform converts height to vertical Unity Y.
"""
from math import pi, sin, cos, hypot
import cake074 as cake
from cake074 import STAR, pairs, interpolate as lerp

SCENES=[(3,6),(7,8),(11,14),(15,18),(19,22),(25,32),(33,37),(38,42),(43,47),
        (50,54),(55,59),(60,65),(66,69),(70,74),(77,79),(80,84),(85,88),(91,92)]
VIEWS={i:v for v,(a,b) in enumerate(SCENES,1)for i in range(a,b+1)}
ENDS={b for a,b in SCENES}
STATIC={4,6,12,14,16,17,22,25,29,30,32,33,36,40,41,44,47,51,52,54,55,59,60,64,67,69,72,79,80,83,87,91}
TICKS={i:30 if i in STATIC else 60 for i in VIEWS}
RING=list(range(len(STAR)))
CUT=cake.slice_at()
FIRST=CUT['rejected'][0]
CONTACT=cake.trials()
# x,y on the projected side, u,v on a flat icing pattern.
A=(-1.05,-.94);B=(-1.05,1.14);C=(1.05,1.14)
D=lerp(A,B,.25);E=lerp(A,C,.25)
def point(a):return (*a,0)
def normal_at_cut():
    return cake.corner(dict(position=point(A),uv=(0,0),normal=(0,1,0)),
                       dict(position=point(C),uv=(1,1),normal=(.96,-.28,0)),-.4,1.2)

def ease(t):
    t=max(0,min(1,t))
    return t*t*(3-2*t)

def texture_triangles(f):
    # U+V gives diagonal stripes. Reuse the two new vertices in all three triangles.
    a,b,c,d,e=(*A,0.),(*B,1.),(*C,2.),(*D,f),(*E,2*f)
    return (a,d,e),(d,b,c),(d,c,e)

def trim(tri,cut,sign):
    loop=[]
    for a,b in pairs(list(tri)):
        p,q=(a[2]-cut)*sign,(b[2]-cut)*sign
        if p>=0:loop.append(a)
        if p*q<0:loop.append(lerp(a,b,p/(p-q)))
    return loop

def stripes(f):
    for tri in texture_triangles(f):
        for n in range(10):
            poly=trim(tri,n*.2,1)
            if not poly:continue
            poly=trim(poly,(n+1)*.2,-1)
            for j in range(1,len(poly)-1):
                yield (poly[0],poly[j],poly[j+1]),(11 if n%2 else 8)

def path(mode,phase,case):
    a,b=((-1.48,.21,0),(1.48,.21,0)) if case=='between' else ((0,0,1.96),(0,0,-1.36))
    last=CONTACT[case][mode]
    idx=round(120*phase)
    stopped=last is not None and idx>=last
    if stopped:idx=last-1
    return lerp(a,b,idx/120),stopped

def vertex(a,shift=0,dx=0,turn=0):
    x,z,h=a
    return (dx+x,h*cos(turn)-z*sin(turn)+shift,h*sin(turn)+z*cos(turn))

def pose(i,tick):
    v=VIEWS[i];k=i-SCENES[v-1][0]
    assert 0<=tick<=TICKS[i]
    t=ease(tick/TICKS[i])
    faces=[];lines=[];things=[];marks=[];stats=[]
    pitch=0.;yaw=0.;scale=287.;focus=.04;flags=0
    def face(a,b,c,col):faces.extend((*a,*b,*c,col))
    def rod(a,b,col=7,r=.013):lines.extend((*a,*b,col,r))
    def loop(seq,col=7,r=.013):
        for a,b in pairs(list(seq)):rod(a,b,col,r)
    def prop(form,p,dims,color,angle=0):things.extend((*p,*dims,angle,color,form))
    def ball(p,col,r=.045):
        x,y,z=p;prop(4,(x,y-r,z),(r*2,r*2,r*2),col)
    def plane(p,z=0):return (*p,z)
    def pointdot(p,col,r=.047):ball(plane(p,-.06),col,r)
    def edge(a,b,col=7,r=.016):rod(plane(a,-.04),plane(b,-.04),col,r)
    def arrow(origin,tip,col):
        x,y=tip;u,w=x-origin[0],y-origin[1]
        mag=hypot(u,w)
        if mag<.04:return
        u/=mag;w/=mag
        edge(origin,tip,col,.023)
        for d in [-1,1]:edge(tip,(x-.12*u+d*.063*w,y-.12*w-d*.063*u),col,.022)
    def sides(name,dh=0,dx=0,cut=CUT,turn=0,wire=False):
        tags=cut['old'] if name==0 else cut['openSides'][name]
        for ids in tags:
            xyz=[cut['points'][j]for j in ids]
            top=len({p[2]for p in xyz})==1
            corners=[vertex(a,dh,dx,turn)for a in xyz]
            face(*corners,12 if top else 11)
            if wire:loop(corners,8,.009)
            if not top:
                for h in (-.22,.18,.55,.93):
                    hits=[lerp(a,b,(h-a[2])/(b[2]-a[2]))for a,b in pairs(xyz)if min(a[2],b[2])<h<max(a[2],b[2])]
                    if len(hits)==2:rod(*[vertex(a,dh,dx,turn)for a in hits],12,.028)
    def cover(sign,dh,dx=0,turn=0,col=8,finish=False,cut=CUT):
        for ids in cut['cap']:
            points=[vertex(cut['points'][j],dh,dx,turn)for j in ids]
            if sign>0:points.reverse()
            face(*points,col)
        if finish:
            # Sample only points strictly inside a valid triangle of the cap.
            for j,tri in enumerate(cut['turns']):
                a,b,c=[STAR[q]for q in tri]
                for m in range(7):
                    x,z=lerp(lerp(a,b,.10+(m*17+j*5)%78*.01),c,.09+(m*13+j*7)%70*.01)
                    ball(vertex((x,z,-.006*sign),dh,dx,turn),13,.012+.006*(m%3))
    def split(h,dx=0,sealed=False,crumb=False,turn=0):
        for sign in (-1,1):
            dy=sign*h
            sides(sign,dy,dx,turn=turn if sign>0 else 0)
            if sealed:cover(sign,dy,dx,turn if sign>0 else 0,finish=crumb)
    def table(y,diam=2.88):
        prop(0,(0,y-.145,0),(diam,.14,diam),9)
    def rim(h,c=7,r=.014):
        loop([vertex((x,z,h)) for x,z in STAR],c,r)
    def mesh_cap(count):
        for j,tri in enumerate(CUT['turns'][:count]):
            xyz=[(STAR[q][0],.01,STAR[q][1])for q in tri]
            face(*xyz,[1,0,6,5,8,2,12,1][j])
            loop(xyz,9,.009)
    if v in (1,2,3,10,15,18):
        pitch=26.;focus=.45;scale=233.
        if v==1:
            pitch=43-22*(t if i==5 else int(i>5))
            yaw=16*(1-t) if i==3 else 0
            gap=.43*(t if i==5 else int(i>5))
            if gap:
                sides(-1);sides(1,gap)
                rim(0);rim(gap)
            else:sides(0)
            table(-.4)
        elif v==2:
            # Fixed height first. The line rises above the seam of the prepared pair.
            gap=.21*(t if i==8 else 0)
            split(gap,sealed=True)
            rim(.4*(t if i==8 else 0)+gap,1,.014)
            rim(gap)
            prop(1,(-1.57,-.61,0),(.65,.56,.61),12)
        elif v==3:
            table(-.4);sides(0)
            pitch=24+18*(t if i==13 else int(i>13));yaw=11*(t if i==13 else int(i>13))
            rim(.68*(1-t)if i==11 else 0,7)
            if i>=13:
                right=-1.21+2.6*(t if i==13 else 1)
                for z in (-1.12,-.84,-.56,-.28,0,.28,.56,.84,1.12):
                    rod((-1.36,0,z),(right,0,z),1,.012)
                loop([(-1.36,0,-1.12),(right,0,-1.12),(right,0,1.12),(-1.36,0,1.12)],7)
        elif v==10:
            u=0 if i<52 else t if i==52 else 1
            pitch=22+68*u;focus=.55*(1-u)-.44*u
            scale=228+61*u
            sides(-1,-.44);table(-.84)
            if i<52:sides(1,.44);rim(.44,1)
            rim(-.44,4)
            if i>=53:
                n=10*(t if i==53 else 1)
                for j,(a,b) in enumerate(pairs(list(STAR))):
                    if j>=n:break
                    rod(vertex((*a,-.43)),vertex((*lerp(a,b,min(1,n-j)),-.43)),7,.024)
                idx=int(n)%10
                ball(vertex((*lerp(STAR[idx],STAR[(idx+1)%10],n-int(n)),-.39)),3,.054)
        elif v==15:
            pitch=54;focus=-.12;scale=292.
            sides(-1)
            show=i>=78
            cover(-1,0,col=8 if show else 11,finish=show)
            rim(0,7)
            if not show:
                for tri in CUT['turns']:
                    for m in range(-4,5):
                        z=m*.21+.024
                        xyz=[STAR[j]for j in tri]
                        hits=[lerp(a,b,(z-a[1])/(b[1]-a[1]))for a,b in pairs(xyz)if min(a[1],b[1])<z<max(a[1],b[1])]
                        if len(hits)==2:rod(*[vertex((*a,0))for a in hits],12,.03)
            prop(1,(1.22,-.38,.14),(.47,.37,.47),12)
        else:
            scale=213.;pitch=14;focus=.48
            split(.48,sealed=i==92,crumb=i==92)
            rim(-.48);rim(.48)
            prop(1,(-1.54,-.84,0),(.66,.51,.59),12)
        stats=[20,0]if v==18 and i==92 else [v,i]
    elif 4<=v<=9:
        scale=263.;pitch=0.;focus=.05
        prop(2 if v<=7 else 3,(1.28,-1.05,0),(.42,.34,.45),8)
        if v==4 and i==15:
            # Track a side of the whole mesh, followed by its isolated triangle.
            pitch=36*(1-t);yaw=-22*(1-t);scale=257+t*25
            focus=.4
            sides(0,wire=True)
            loop([vertex(CUT['points'][j])for j in (15,14,4)],7,.021)
        elif v==8:
            q=.25 if i in (38,42)else .25+.25*(t if i==39 else 1)
            for triangle,col in stripes(q):face(*(plane(p[:2])for p in triangle),col)
            loop([plane(a,-.021)for a in (A,B,C)],9,.014)
            edge(D,E)
            pointdot(E,3)
            marks=list(E);stats=[q,q*2]
        elif v==9:
            radius=.92
            left=(0.,1.);right=(.96,-.28)
            middle=lerp(left,right,.25)
            normal=normal_at_cut()['normal'][:2]
            for j in range(48):
                a,b=[pi*m/24 for m in (j,j+1)]
                edge((cos(a)*radius,sin(a)*radius),(cos(b)*radius,sin(b)*radius),5,.007)
            pointdot((0,0),9)
            for vec,col in [(left,1),(right,2)]:
                arrow((0,0),lerp((0,0),vec,radius),col)
            if i>=45:
                edge(lerp((0,0),left,radius),lerp((0,0),right,radius),4,.011)
                vec=lerp(left,middle,t)if i==45 else lerp(middle,normal,t if i==46 else 1)
                arrow((0,0),lerp((0,0),vec,radius),7)
                stats=[hypot(*vec)]
            else:stats=[1.]
        else:
            if i in (16,17):
                for a,b,c in [(A,B,C),(A,C,(C[0],A[1]))]:
                    face(*map(point,(a,b,c)),11 if b==B else 4)
                    loop([plane(p,-.02)for p in (a,b,c)],9)
                edge(A,C)
            elif i<29:
                face(*map(point,(A,B,C)),11)
                loop([plane(p,-.02)for p in (A,B,C)],9)
            else:
                face(*map(point,(A,D,E)),2)
                face(*map(point,(D,B,C)),1)
                face(*map(point,(D,C,E)),1 if i<31 else 0)
                loop([plane(p,-.02)for p in (A,B,C)],9)
            if v in (5,6,7):
                y=D[1] if v!=5 else {19:-1.12,20:D[1],21:-1.12,22:-1.12+.70*t}[i]
                # The two upper vertices stay above the plane in all four examples.
                edge((-1.52,y),(1.25,y),1)
                for pt in (A,B,C):pointdot(pt,2 if pt[1]<y else 6)
                flags=sum(1 for p in (A,B,C)if p[1]<y)
                stats=[round(p[1]-y,4)for p in (A,B,C)]
            if v==6:
                if i>=26:
                    edge(A,D,2);edge(A,E,2)
                if i>=27:
                    pointdot(D,7);pointdot(E,7)
                if i>=28:edge(D,lerp(D,E,t if i==28 else 1))
                if i>=31:edge(D,lerp(D,C,t if i==31 else 1),7)
                stats=[int(i>=29),int(i>=30)+int(i>=31)]
            if v==7:
                for j in range(5):
                    a=lerp(A,B,j/4)
                    edge((a[0]-.32,a[1]),(a[0]-.05,a[1]),7 if j==1 else 9,.012)
                if i>=34:edge(A,D,2,.035)
                if i>=35:edge(D,B,6,.035)
                if i>=37:
                    edge(A,lerp(A,E,t),7,.025)
                    pointdot(lerp(A,E,t),7)
                stats=[1,3,4]
    elif v in (11,12,13,14):
        pitch=90;focus=0;scale=302
        if i<73:
            if v<14:table(-.22)
            else:prop(3,(1.13,-.26,-.37),(.36,.23,.38),8)
            ring=[(x,0,y)for x,y in STAR]
            for ids in CUT['turns']:face(*(ring[j]for j in ids),4)
            rim(0,9)
            if v==11:
                for j,p in enumerate(ring):
                    ball(p,3 if j==5 and i>=58 else 7,.052 if j==5 and i>=58 else .039)
                if i>=56:
                    invalid=[vertex((*STAR[j],.022))for j in FIRST[0]]
                    if i>=57:face(*invalid,3)
                    loop(invalid,7,.017)
                    if i>=58:ball(vertex((*STAR[5],.074)),9,.05)
                flags=int(i>=58);stats=[10,5]
            elif v in (12,13):
                count=0 if i<63 else (1 if i<65 else (1+int(6*t)if i==65 else 7+int(t>=.6)if i==66 else 8))
                mesh_cap(count)
                pending=RING.copy()
                for a,b,c in CUT['turns'][:min(7,count)]:pending.remove(b)
                if count<8:
                    pts=[(STAR[k][0],.03,STAR[k][1])for k in pending]
                    loop(pts,7)
                    for p in pts:ball(p,7,.04)
                if 60<=i<=62:
                    ear=[vertex((*STAR[j],.05))for j in CUT['turns'][0]]
                    if i==62:face(*ear,6)
                    loop(ear,6,.028)
                stats=[count,len(pending)if count<8 else 0]
            else:
                if i<71:mesh_cap(8)
                else:
                    for j,tri in enumerate(CUT['cap']):
                        pts=[vertex(CUT['points'][k],.04)for k in tri]
                        face(*pts,(0,1,5,6)[j%4]);loop(pts,9,.008)
                for j,p in enumerate(CUT['points'][20:],20):
                    if j not in CUT['rim']:ball(vertex(p,.06),7,.041)
                stats=[8 if i==70 else 18,10]
        else:
            pitch=42;scale=195;focus=.23
            prop(3,(-1.72,-.95,.03),(.62,.42,.63),8)
            sides(-1,-.06,-1.17)
            cover(-1,-.06,-1.17,finish=True)
            angle=pi*(t if i==74 else 0)
            sides(1,.46,1.17,turn=angle)
            if i==74:cover(1,.46,1.17,turn=angle,finish=True)
            stats=[1 if i==73 else 2]
    elif v in (16,17):
        pitch=6 if v==16 else 47
        scale=250 if v==16 else 221
        focus=.41
        split(.30,sealed=True)
        table(-.7)
        between=v==16
        case='between' if between else 'notch'
        mode=('original' if i<83 else 'pieces')if between else ('hull'if i<=86 else 'pieces')
        segments=([cake.hull_indices(STAR)] if mode=='hull' else CUT['turns'] if mode=='pieces'and not between else [RING])
        if mode=='original':
            for a in [-.4,1.2]:rim(a,3)
            for x,z in STAR:rod((x,-.4,z),(x,1.2,z),3)
        else:
            for tri in segments:
                for h in (1.5,.30,-.30,-.70):
                    loop([vertex((*STAR[q],h)) for q in tri],3 if mode=='hull' else 6,.009)
        phase=t if i in (82,84,86,88)else 0
        orb,stop=path(mode,phase,case)
        ball(vertex(orb),7,.086)
        marks=list(vertex(orb));flags=int(stop)
        stats=[len(segments),round(phase*120),CONTACT[case][mode] or -1]
    else:raise ValueError(i)
    return dict(id=i,tick=tick,view=v,pitch=pitch,yaw=yaw,focus=focus,scale=scale,progress=t,
                step=k,flags=flags,marks=marks,stats=stats,things=things,lines=lines,faces=faces)

def testposes():
    for i,length in TICKS.items():
        interval=5 if i in (3,5,8,11,13,15,22,28,31,37,39,45,46,52,53,65,66,74,82,84,86,88)else 10
        for tick in sorted(set(range(0,length+1,interval))|{length//2}):
            yield pose(i,tick)
