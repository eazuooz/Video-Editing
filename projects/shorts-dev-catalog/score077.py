"""A 60 Hz lesson on why drawing and simulating a mane are different jobs."""
import numpy as np
from functools import lru_cache
import mane077 as m
import neck077 as neck

SCENES=[(3,6),(7,10),(11,14),(17,19),(20,22),(23,26),(27,30),(31,33),
        (36,40),(41,44),(45,47),(48,50),(53,55),(56,59),(60,62),(65,68),
        (69,72),(73,75),(78,82),(83,86),(87,89)]
VIEWS={i:v for v,(a,b) in enumerate(SCENES,1) for i in range(a,b+1)}
ENDS={b for _,b in SCENES}
LONG={3,18,20,25,40,43,54,57,66,71,73,79,87,89}
SHORT={4,5,7,8,9,12,13,14,19,22,23,27,28,29,32,33,37,39,41,42,44,47,49,50,55,56,58,60,62,65,67,69,72,74,75,78,80,82,84,86,88}
TICKS={i:75 if i in LONG else 30 if i in SHORT else 60 for i in VIEWS}
WHITE=0xfff1d6
MINT=0x7dffbf
GOLD=0xffce4c
BLUE=0x60d7ff
RED=0xff674e
GREY=0x637e95
INK=0x30445d

class Scene:
    def __init__(self):
        self.dots=[];self.lines=[];self.faces=[];self.marks=[]
        self.stats=[];self.flags=0;self.turn=0.
        self.focus=(.675,1.64,0.)
        self.camera=(22.,-14.,975.)

    def line(self,a,b,c=WHITE,w=.004):
        self.lines.extend((*a,*b,c,w))

    def chain(self,seq,c=WHITE,w=.004):
        for a,b in zip(seq,seq[1:]):self.line(a,b,c,w)

    def dot(self,p,c=GOLD,w=.012):
        self.dots.extend((*p,w,c))

    def mark(self,*points):
        for p in points:self.marks.extend(p)

    def face(self,tri,c):
        self.faces.extend([*tri[0],*tri[1],*tri[2],c])

    def bar(self,start,end,y,c,w=.072):
        a=(start,y-w,0);b=(end,y-w,0);d=(start,y+w,0);f=(end,y+w,0)
        self.face([a,b,d],c)
        self.face([d,b,f],c)

    def horse(self,angle=0.,muted=False):
        self.turn=angle
        self.flags=3 if muted else 1

    def pack(self,i,t):
        x,y,z=self.focus
        tilt,yaw,scale=self.camera
        def shift(q,width,offsets):
            if not q:return []
            vals=np.array(q,dtype=float).reshape(-1,width)
            for a in offsets:
                vals[:,a]-=x;vals[:,a+2]-=z
            return vals.round(7).ravel().tolist()
        return dict(id=i,tick=t,view=VIEWS[i],flags=self.flags,step=int(10*t/TICKS[i]),progress=t/TICKS[i],
            pitch=tilt,yaw=yaw,scale=scale,focus=float(y),turn=float(self.turn),centreX=float(x),centreZ=float(z),
            marks=shift(self.marks,3,[0]),lines=shift(self.lines,8,[0,3]),dots=shift(self.dots,5,[0]),
            stats=np.array(self.stats,dtype=float).round(7).tolist(),faces=shift(self.faces,10,[0,3,6]))

def blend(a,b,u):
    return (1.-u)*np.asarray(a)+u*np.asarray(b)

def grow(curve,u):
    r=np.clip(u,0.,1.)*(len(curve)-1)
    j=min(int(r),len(curve)-2)
    return list(curve[:j+1])+[blend(curve[j],curve[j+1],r-j)]

def draw_hair(s,paths,keys=range(100),colours=neck.TINT,width=.0033,bright=()):
    for j in keys:
        col=GOLD if j in bright else int(colours[j])
        s.chain(paths[j],col,width*(1.6 if j in bright else 1.))

def wire(s,tri,c=WHITE,r=.002):
    s.chain([*tri,tri[0]],c,r)

def full(s):
    s.focus=(.14,.97,0.);s.camera=(6.,1.,313.)

def portrait(s):
    s.focus=(.857,1.625,0.);s.camera=(13.,-15.,674.)

def show(s,k,marks=True):
    a=neck.snapshot(k)
    s.horse(a['yaw'])
    draw_hair(s,a['lines'])
    j=neck.GUIDE
    root=a['roots'][j];tip=a['lines'][j,-1]
    if marks:
        s.dot(root,MINT,.019);s.dot(tip,GOLD,.022)
    s.mark(root,tip)
    s.stats=[100,10,k,*root,*tip]

def strand(s,i,t,u):
    curve=neck.snapshot(0)['lines'][neck.STRAND].copy()
    if i in (7,8):
        portrait(s)
        if i==7:
            s.horse(0.,True)
            draw_hair(s,neck.snapshot(0)['lines'],bright=(neck.STRAND,))
        else:
            s.focus=blend(s.focus,(.815,1.676,-.135),u)
            s.camera=(13.,-15.+60*u,674+1090*u)
    else:
        s.focus=(.815,1.676,-.135);s.camera=(13.,45.,1764.)
    if i>=13:curve[3,0]+=.080*(u if i==13 else 1)
    if i!=11:s.chain(curve,GOLD,.0057)
    if i>=11:
        count=int(1+u*6) if i==11 else 7
        for j in range(count):s.dot(curve[j],RED if j==3 and i>=13 else MINT,.013)
        s.stats=[count,6 if i>11 else 0,curve[3,0]]
        s.mark(*curve[:count])
    else:
        s.dot(curve[0],MINT,.013);s.mark(*curve[[0,3,6]])
        s.stats=[100 if i==7 else 1]

def attach(s,i,u):
    if i<20:
        rot=(0 if i==17 else .48*u if i==18 else .48)
        s.horse(rot,True)
        s.focus=(.865,1.68,.06);s.camera=(40.,-24.,1140.)
        start=neck.root()
        end=neck.root(rot)
        s.chain(neck.snapshot(0)['lines'][neck.STRAND],GOLD,.007)
        s.line(start,end,RED,.004)
        s.dot(end,BLUE,.016);s.dot(start,RED,.017)
        s.mark(start,end);s.stats=[np.linalg.norm(start-end),rot]
    elif i<=22:
        s.horse(0.,True)
        q=u if i==20 else 1
        s.focus=blend((.842,1.643,0),(.733,1.686,0),q)
        s.camera=(15+40*q,-11.,680+680*q)
        for tri in m.crest().faces[:14]:
            wire(s,tri,BLUE,.00155)
        wire(s,neck.CORNERS,GOLD,.0026)
        s.dot(neck.root(),RED,.0058)
        s.mark(neck.root(),*neck.CORNERS);s.stats=[14,28]
    elif i<=26:
        rot=.48*(0 if i<=24 else u if i==25 else 1.)
        points=neck.surface(rot);p=neck.root(rot)
        s.focus=points.mean(0);s.camera=(61.,-13.,5660.)
        s.face(points,INK)
        wire(s,points,WHITE,.0009)
        for corner,col in zip(points,(RED,MINT,GOLD)):
            if i>=24:s.line(p,corner,col,.0006)
            s.dot(corner,col,.0027)
        s.dot(p,WHITE,.00235)
        s.mark(*points,p)
        s.stats=[rot,*neck.WEIGHTS,*p]
    else:
        s.focus=(.73,1.681,0);s.camera=(62.,-13.,1560.)
        p=m.plant()
        chosen=7 if i==28 else 13 if i==29 else -1
        for j,tri in enumerate(m.crest().faces):
            s.face(tri,0x3d6574 if j!=chosen else 0xb36234)
            wire(s,tri,GOLD if j==chosen else GREY,.001)
        if i==27:ids=[neck.STRAND]
        elif i<30:ids=np.flatnonzero(p.triangle==chosen)
        else:ids=range(1+int(u*99))
        for j in ids:s.dot(p.roots[j],MINT,.0036)
        s.mark(p.roots[ids[0]],p.roots[ids[-1]])
        s.stats=[chosen,len(ids)]

def shape(s,i,u):
    s.horse(0.,True)
    p=m.plant()
    if i<34:
        s.camera=(57.,-9.,960.)
        q=.08+.92*u if i==31 else 1.
        flat=neck.straight()
        for strand in flat:s.chain(grow(strand,q),GOLD,.003)
        s.mark(flat[24,0],grow(flat[24],q)[-1])
        s.stats=[100,round(q*6)]
    elif i<=38:
        full(s)
        for j in range(7):
            x=-.56+.09*j
            y=1.31-.08*((j-3)/3)**2
            start=np.array([x,y,-.31])
            end=start+np.array([-.05,-.174*(u if i==37 else 1),-.035])
            s.line(start,end,GOLD,.009);s.dot(start,MINT,.012)
        s.mark(start,end)
        if i==38:
            for j in range(6):
                start=np.array([.356,.845-j*.058,-.29])
                end=start+np.array([-.071*u,-.19*u,-.026])
                s.line(start,end,BLUE,.009);s.dot(start,MINT,.012)
            s.mark(start,end)
        s.stats=[7,6 if i==38 else 0]
    elif i<=44:
        s.camera=(62 if i<41 else 35,-12.,827.)
        gather=0 if i<43 else .52*(u if i==43 else 1)
        curves=m.style(gather)
        if i<41:
            curves=blend(neck.straight(),curves,.45*u if i==39 else .45+.55*u)
        bright=range(20,29) if i>=41 else ()
        draw_hair(s,curves,colours=[BLUE]*100,width=.00295,bright=bright)
        if i>=42:
            for j in bright:s.dot(curves[j,0],MINT,.006)
        s.mark(*curves[[24,74],0],*curves[[24,74],6])
        s.stats=[gather,np.linalg.norm(curves[22,-1]-curves[26,-1])]
    else:
        s.camera=(65,-14.,991.)
        s.focus=(.717,1.652,0.)
        if i==50:s.flags=0
        if i!=50:
            if i>=46:
                for tri,col in neck.swatch_faces():
                    s.face(tri+np.array([0,.003,0]),col)
            for j,p0 in enumerate(p.roots):
                s.dot(p0+[0,.004,0],int(neck.TINT[j]) if i>45 else WHITE,.0049)
            s.dot(p.roots[40]+[0,.006,0],GOLD if i>=46 else WHITE,.011)
        if i>=48:
            selected=[40] if i<50 else range(100)
            paths=m.style()
            if i==48:s.chain(grow(paths[40],.2+.8*u),WHITE,.005)
            else:draw_hair(s,paths,selected,width=.005 if i==49 else .0038)
        s.mark(*p.roots[[14,24,40]])
        s.stats=[53,47,neck.TINT[40]]

def move(s,i,t,u):
    if i in (53,54,55):
        k=0 if i==53 else t if i==54 else 75
        a=neck.snapshot(k)
        s.horse(a['yaw'],True)
        s.camera=(49.,-26.,890.)
        draw_hair(s,a['target'],bright=(44,))
        s.mark(*a['target'][44,[0,6]])
        s.dot(a['target'][44,-1],GOLD,.014)
        s.stats=[k,*a['target'][44,-1]]
    elif i<=57:
        k=0 if i==56 else t
        a=neck.snapshot(k)
        s.horse(a['yaw'],True)
        s.camera=(55.,-32.,1500.)
        s.focus=(.852,1.703,0.)
        curve=a['lines'][44]
        s.chain(curve,GOLD,.0075)
        for j,x in enumerate(curve):s.dot(x,MINT if j==0 else WHITE,.012)
        if k>31:
            tip=neck.snapshot(31)['lines'][44,-1]
            s.dot(tip,RED,.008);s.line(tip,curve[-1],RED,.003)
        s.mark(*curve);s.stats=[k,*curve[0],*curve[-1]]
    elif i<=59:
        guess,after=neck.restore(14)
        curve=guess if i==58 else blend(guess,after,u)
        s.focus=curve.mean(0);s.camera=(38.,-64.,1780.)
        s.chain(curve,RED if i==58 else MINT,.006)
        for j,x in enumerate(curve):s.dot(x,GOLD if j==0 else WHITE,.012)
        s.mark(*curve)
        s.stats=[np.max(np.abs(neck.stretch(curve)-neck.stretch(after))),neck.stretch(curve)[0]/neck.stretch(after)[0]]
    elif i<=62:
        s.camera=(50.,-6.,859.)
        count=1 if i==60 else 1+int(99*u) if i==61 else 100
        curves=m.style()
        draw_hair(s,curves,range(count),[BLUE]*100,.0034)
        q=curves[0]
        s.chain(q,GOLD,.005)
        for j,x in enumerate(q):s.dot(x,WHITE,.008)
        s.mark(q[0],q[-1]);s.stats=[count,6*count]
    else:
        ids=list(m.plant().guides)
        k=t if i in (66,71,73) else 75 if i in (67,68,72,74,75) else 0
        a=neck.snapshot(k);paths=a['lines']
        s.camera=(67.,0.,732.)
        s.focus=(.695,1.65,.038)
        if i<=68:
            if i==65:draw_hair(s,paths,colours=[GREY]*100,width=.002)
            draw_hair(s,paths,ids,[MINT]*100,width=.0064)
            for z in ids:s.dot(paths[z,0],GOLD,.011)
            s.mark(*paths[ids,0])
            s.stats=[len(ids),len(ids)*6]
        elif i<=72:
            s.camera=(41.,-58.,1790.);s.focus=(.835,1.715,0.)
            if i==69:s.camera=(40.,-29.,853.);s.focus=(.69,1.63,0.)
            if i==69:
                draw_hair(s,paths,[j for j in range(100) if j not in ids],[GREY]*100,.003)
            if i>=70:
                s.chain(paths[44],MINT,.006)
                s.dot(paths[44,0],WHITE,.011)
                s.line(paths[44,0],paths[40,0],WHITE,.003)
            s.chain(paths[40],GOLD,.0048)
            s.dot(paths[40,0],GOLD,.011)
            for j in (40,44):
                if i>=71:
                    s.dot(a['target'][j,-1],RED,.007)
                    s.line(a['target'][j,-1],paths[j,-1],RED,.0027)
                    s.dot(paths[j,-1],MINT if j==44 else GOLD,.009)
            s.mark(*paths[40,[0,-1]],*paths[44,[0,-1]])
            s.stats=[40,m.plant().guides[m.plant().assigned[40]],*np.linalg.norm((paths-a['target'])[[40,44],-1],axis=-1)]
        else:
            draw_hair(s,paths,colours=[BLUE]*100,width=.003)
            draw_hair(s,paths,ids,[GOLD]*100,width=.0064)
            s.mark(*paths[ids,0]);s.stats=[100,10,600,60]

def timing(s,i,t,u):
    if i==78:
        portrait(s)
        show(s,int(u*31))
    elif i==79:
        s.camera=(22,-9.,879.)
        draw_hair(s,m.style(),width=.0035)
        s.mark(*m.plant().roots[[4,44]])
        s.stats=[100]
    elif i<=82:
        s.focus=(0.,0.,0.);s.camera=(0.,0.,432.)
        count=1+int(55*u) if i==82 else 1
        for j in range(count):
            x=-.8+(j%8)*.23;y=.57-(j//8)*.19
            for v in range(5):
                s.line((x-.052+v*.026,y-.057,0),(x-.017+v*.026,y+.057,.01),GOLD if j==0 else BLUE,.008)
        s.mark((-.8,.57,0),(x,y,0));s.stats=[count,10000*count]
    else:
        s.focus=(0.,0.,0.);s.camera=(0.,0.,435.)
        if i==83:
            count=1+int(u*59)
            for j in range(count):
                x=-.9+j%10*.2;y=.48-j//10*.20
                s.bar(x-.075,x+.075,y,GOLD if not j else BLUE,.071)
            s.mark((-.9,.48,0),(x,y,0));s.stats=[count]
        else:
            budget=1000/60;frac=3.8/budget
            s.bar(-.93,.93,.22,BLUE,.10)
            s.bar(-.93,.93,-.22,GREY,.10)
            x=-.93+1.86*frac*(u if i==85 else int(i==86))
            if i>=85:s.bar(-.93,x,-.22,GOLD,.10)
            s.mark((-.93,.22,0),(.93,.22,0),(x,-.22,0))
            s.stats=[budget,3.8,frac]

@lru_cache(120)
def pose(i,t):
    if i not in VIEWS or not 0<=t<=TICKS[i]:raise ValueError((i,t))
    v=VIEWS[i]
    u=t/TICKS[i];u=u*u*(3-2*u)
    s=Scene()
    if v in (1,21):
        if i in (3,87):
            portrait(s)
            s.focus=blend((.14,.97,0.),s.focus,u)
            s.camera=(6+7*u,1-16*u,313+361*u)
            show(s,0,False)
        elif i in (6,89):
            s.camera=(56.,-5.,703.)
            show(s,75 if i==6 else t)
            draw_hair(s,neck.snapshot(75 if i==6 else t)['lines'],m.plant().guides,[MINT]*100,.006)
        else:
            s.camera=(57.,-29.,949.);s.focus=(.698,1.63,.076)
            show(s,round(t*31/30) if i==4 else 31+t if i==5 else t)
    elif v<=3:strand(s,i,t,u)
    elif v<=7:attach(s,i,u)
    elif v<=12:shape(s,i,u)
    elif v<=18:move(s,i,t,u)
    else:timing(s,i,t,u)
    return s.pack(i,t)

def testposes():
    for i,last in TICKS.items():
        samples=range(0,last+1,5 if i in LONG or i in (4,5,26,31,59,85) else 10)
        for t in sorted(set(samples)|{last//2}):yield pose(i,t)
