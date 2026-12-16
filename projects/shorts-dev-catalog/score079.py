"""Cues for a physical finish gate, a rotating bar and measured confetti paths."""
import math
from series import P,Q,read
from paper079 import values,peak,step,slot,TURN,COUNT,INITIAL,ORDER
from math import sin,cos,tau

SCENES=((3,6),(7,9),(12,15),(16,19),(20,22),(23,25),(26,29),(30,34),(35,38),(39,41),(42,45),(48,50),(51,54),(55,58),(61,64),(65,68),(69,72),(73,77),(78,80),(81,84),(85,87),(88,90),(91,93),(96,98),(99,101),(104,107),(108,111))
VIEWS={i:v for v,(a,b) in enumerate(SCENES,1)for i in range(a,b+1)}
ENDS={b for a,b in SCENES}
LONG={4,6,9,15,18,21,22,29,34,38,40,43,49,50,52,54,55,56,68,70,72,74,78,79,81,85,90,93,98,101,105,107,109,111}
TICKS={i:60 if i in LONG else 35 for i in VIEWS}
TICKS.update({55:63,35:28,37:27,87:25,58:22,106:27})
GOLD,BLUE,PINK=0xffd649,0x48e4ff,0xff628b
DARK,WHITE,TEAL,DIM=0x13263d,0xf8faff,0x70eab4,0x487395
M=read(P/'trials/079-measure.json')
runs=read(Q/'079'/M['measurementPath'])['results']['durations']
PEAKS=[peak(item) for item in M['checks']]
PALETTE=(GOLD,BLUE,PINK)
def mix(a,b,t):return a+(b-a)*t
def clamp(x):return max(0.,min(1.,x))

class Stage:
    def __init__(self,i,t):
        self.v=v=VIEWS[i]
        self.i=i
        first,last=SCENES[v-1]
        self.p=p=t/TICKS[i]
        self.u=u=p*p*(3-2*p)
        self.local=(i-first+p)/(last+1-first)
        self.s=dict(id=i,tick=t,view=v,pitch=0.,yaw=0.,focus=0.,scale=100.,progress=u,tracked=0,step=0,flags=0,
                    dots=[],lines=[],boxes=[],strips=[],marks=[],stats=[],clock=self.local,quantity=0)
    def mark(self,*points):
        for pt in points:self.s['marks'].extend(pt)
    def cube(self,x,y,z,w,h,d,c):
        if min(w,h,d)>0:self.s['boxes'].extend([x,y,z,w,h,d,c])
    def dot(self,p,c,r=.118):self.s['dots'].extend([*p,r,c])
    def bar(self,a,b,c,r=.04):self.s['lines'].extend([*a,*b,c,r])
    def paper(self,p,c,size=1.,w=0.):self.s['strips'].extend([*p,c,size,w])
    def axes(self,x,y,w,h):
        self.cube(x,y,1.,w,.043,.14,DIM)
        self.cube(x,y,1.,.043,h,.14,DIM)
    def pack(self,n,mode,f):
        self.s.update(quantity=n,flags=mode,step=f)
        for j in sorted({0,n//2,n-1}) if n else ():
            a=step(j,f) if mode!=2 else (3181*f)%TURN
            dx=values(a)[0] if mode==4 and self.v==26 else sin(tau*a/TURN)
            x=(j%45-22)*.17;y=2.70-j//45*.1;z=.04*cos(j*.33)
            if mode in (2,3):x=x*.81+1.2*dx;z=.62*cos(tau*a/TURN)
            if mode==4:
                drop=((j//45)/55+self.local*(1.03+.018*(j%13)))%1
                x=x*.73+1.20*dx
                y=3.15-5.48*drop
                z=.84*cos(tau*a/TURN)+.52*sin(j*1.29)+.65
            if mode==5:x=x*.81+1.2*dx;y=1.4+y*.44
            self.mark((x,y,z))
        self.s['tracked']=len(self.s['marks'])//3
    def card(self,x,y,z,c):
        self.cube(x,y,z,.86,1.02,.08,c)
        for j in range(3):self.cube(x,y+.25-j*.25,z-.05,.56,.078,.07,DARK)
    def desk(self):
        v,i,u=self.v,self.i,self.u
        self.s.update(pitch=12.,yaw=-7.)
        x=-2.28
        if v==15:
            self.cube(x,-.78,0,3.12,.22,2.3,0xf0aa64)
            for a in (-1,1):
                for b in (-1,1):self.cube(x+1.25*a,-1.78,.82*b,.2,2.,.2,0x9b6856)
            for j in range(4):self.cube(2.6,-2.4+1.35*j,.48,2.22,.14,1.32,0xda8c57)
            for a in (-1,1):self.cube(2.6+1.05*a,-.45,.48,.16,4.28,1.32,0xea9856)
            for j in range(6):
                self.cube(1.97+.254*j,-1.82,.32,.21,.94,.6,(BLUE,PINK,TEAL)[j%3])
            k={61:0,62:0,63:u,64:1-u}[i]
        else:
            self.cube(x-1.,-.1,0,1.23,1.56,1,BLUE)
            for j in range(6):
                self.cube(x-1.,-.65+.22*j,-.52,.74,.082,.15,DARK)
            self.cube(x+.38,0,0,1.38,1.67,.42,TEAL)
            self.cube(2.65,.23,0,2.48,3.54,.42,DIM)
            for j in range(4):
                self.card(2.11+j%2*1.08,-.73+(j//2)*1.24,-.34,WHITE)
            x+=.38
            k=1-u if i==65 else (1-clamp((u-.28)*1.7) if i==68 else 0)
        p=(mix(x,2.60,k),mix(-.07,.92,k)+sin(k*math.pi)*.86,-.61)
        self.card(*p,GOLD);self.mark(p)
        if i in (64,65,68):self.bar((x,-.65,-.39),(2.6,-.65,-.39),GOLD)
        self.s['stats']=[k]
    def finish(self):
        i,v,u,t=self.i,self.v,self.u,self.local
        self.s.update(pitch=11.,yaw=8-16*t)
        self.pack(280 if i==3 else (0 if v==1 else COUNT),4,round(63*t))
        phase=t*1.65
        if v==1:
            pt=(2.75*sin(tau*phase),2.2-3.86*t,-.56)
            self.paper(pt,GOLD,1.52,phase*8)
            self.mark(pt)
            if i>=5:
                for j in range(12):
                    b=phase-(j+1)*.017
                    self.dot((2.75*sin(tau*b),pt[1]+(j+1)*.06,-.42),BLUE,.08)
        else:self.mark((-3.88,1.,0),(3.88,1.,0))
    def spin(self):
        v,i,u=self.v,self.i,self.u
        if v==3:phase=.0 if i<14 else (i-14+self.p)*.145
        elif v==4:phase={16:0,17:.18,18:.32,19:.68}[i]+self.p*{16:.18,17:.14,18:.36,19:.32}[i]
        else:phase=.25*(.5*self.local if i<=27 else (.25+.75*u if i==28 else 1.))
        angle=tau*phase
        xc=1.91*sin(angle)
        tip=(xc,.66+1.91*cos(angle),-.41)
        pc=(xc,-2.13,-.64)
        self.axes(0,.66,4.68,4.04)
        for j in range(56):
            a=j*tau/56
            self.dot((1.91*sin(a),.66+1.91*cos(a),.37),GOLD if v==7 and 0<a<=angle else DIM,.054)
        self.bar((-xc,.66-1.91*cos(angle),-.15),tip,PINK,.117)
        self.dot((0,.66,-.35),WHITE,.2)
        self.mark(tip,pc)
        if i>=13:self.dot(tip,GOLD,.187)
        if i>=14:
            self.bar((-2.12,-2.13,.1),(2.12,-2.13,.1),DIM)
            self.bar(tip,pc,WHITE,.024)
            self.bar((0,-2.13,-.39),pc,BLUE,.06)
            if v==4:
                for j in range(6):
                    self.dot((1.91*sin(angle-j*.108),-2.13,-.49),BLUE,.066)
                self.paper(pc,GOLD,.91,tau*phase)
            else:self.dot(pc,GOLD,.16)
        self.s['stats']=[phase,xc/1.91]
    def table(self):
        i,u=self.i,self.u
        if i<22:
            count=round(mix(8,1024,u)) if i==21 else 8
            for j in range(count):
                a=j*tau/count
                self.bar((1.97*sin(a),1.97*cos(a),.4),(2.51*sin(a),2.51*cos(a),.4),GOLD if j==0 else BLUE,min(.055,4.4/count))
            self.mark((0,2.51,.4),(0,-2.51,.4));self.s['stats']=[count]
            return
        k=2 if i<23 else (int(u*2) if i==23 else 2)
        for j in range(5):
            x=(j-2)*1.66
            self.cube(x,1.1,.1,1.55,.91,.56,GOLD if j==k else DIM)
            self.cube(x,-.03,.1,1.55,1.16,.56,TEAL if j==k else WHITE)
        pt=(-3.32+1.66*k,-.87-1.04*(u if i==24 else int(i==25)),-.26)
        self.dot(pt,GOLD,.146);self.mark(pt,(0,1.1,0))
        self.s['stats']=[k+82,values((82+k)*256)[0]]
    def curve(self):
        i,u=self.i,self.u
        self.axes(0,0,8.22,4.96)
        for j in range(3 if i in (31,32,33) else 5):
            self.dot((-4+2*j,2.31*sin(math.pi*j/2),-.41),GOLD,.133)
        end=0 if i<33 else (.5*u if i==33 else .5+.5*u)
        if i==30:end=u
        for j in range(1,97):
            a=(j-1)/96;b=j/96
            if a>=end:break
            def xy(f):return (-4+f*8,2.31*values(int(f*TURN)%TURN)[2],0)
            self.bar(xy(a),xy(min(b,end)),PINK,.058)
        self.mark((-4,0,0),(-2,2.31,0),(0,0,0))
    def compare(self):
        i,u=self.i,self.u
        if self.v==11:
            a=int(255*u if i==43 else 255 if i>43 else 0)
            positions=[-1.95+6.4*values(a)[m]*100 for m in (0,1)]
        else:
            f={35:0,36:0,37:.054*u,38:.054+.021*u,39:.075+.175*u,40:.25+.175*u,41:.425}[i]
            a=int(TURN*f)
            positions=[-3.64+7.28*k for k in values(a)]
        self.s['stats']=[a,*positions]
        for j,x in enumerate(positions):
            y=(1-j)*1.82 if self.v!=11 else 1.15-2.3*j
            self.bar((-3.82,y,.66),(3.82,y,.66),DIM)
            self.paper((x,y,-.35),PALETTE[j],.81,1.)
            self.mark((x,y,-.35))
            self.bar((x,y-.53,-.1),(x,y+.53,-.1),PALETTE[j],.038)
        self.bar((positions[1],-2.5,.34),(positions[1],2.5,.34),WHITE,.019)
    def crowd(self):
        i,u,v,t=self.i,self.u,self.v,self.local
        if v==12:
            n={48:max(1,round(45*u)),49:45*(1+round(54*u)),50:COUNT}[i]
            self.pack(n,1,0)
            if i==48:
                for column in range(min(5,n)):
                    a=(column-2)*1.14
                    self.paper((a,-.34,.1),PALETTE[column%3],1.14,.8+column*.7)
                self.bar((-3.74,2.49,0),(-2.76,.43,0),DIM)
                self.bar((-3.06,2.49,0),(2.76,.43,0),DIM)
            self.mark((-3.74,2.7,0),(-3.74+(n-1)%45*.17,2.7-((n-1)//45)*.10,0))
            return
        if v==13:
            self.pack(COUNT,2 if i==51 else 3,round(63*(self.p if i in (53,54) else t)))
            self.mark((0,0,0),(-3,1.4,0),(3,-1.4,0))
            return
        f=round(63*self.p) if i==55 else 63
        self.pack(COUNT if i<=56 else 0,5,f)
        for j in range(64):
            x=(j%16-7.5)*.48;y=-.64-j//16*.47
            self.cube(x,y,-.38,.39,.37,.24,BLUE if j<=f else DIM)
        self.mark(((f%16-7.5)*.48,-.64-f//16*.47,-.38),(0,1.23,0))
    def copies(self):
        i,u=self.i,self.u
        many=i>=71
        for j in range(5):
            x=(j-2)*1.77
            self.paper((x,1.9,-.4),PALETTE[j%3],.95,self.local+j)
            dest=j
            if i==72:dest=sorted(ORDER[:5]).index(ORDER[j])
            end=(dest-2)*1.77 if many else (x*u if i==70 else 0)
            self.card(end,-1.57,-.08,TEAL)
            self.bar((x,1.37,0),(end,-.97,0),GOLD if j==1 else BLUE,.04)
            self.mark((x,1.9,-.4),(end,-1.57,-.08))
    def median(self):
        i,u=self.i,self.u
        times=runs[0]['trials']
        ordered=sorted(range(31),key=times.__getitem__)
        for j,t in enumerate(times):
            rank=ordered.index(j)
            k=j if i==73 else (mix(j,rank,u) if i==74 else rank)
            h=(t/max(times))*3.82*(clamp(u*31-j) if i==73 else 1)
            x=(k-15)*.273
            y=-1.8+h*.5
            c=GOLD if i>=75 and rank==15 else BLUE
            self.cube(x,y,-rank*.01,.205,h,.38,c)
            if rank==15:self.mark((x,y+h*.5,0),(x,-1.8,0))
        self.s['stats']=[times[ordered[15]]]
    def bars(self):
        v,i,u=self.v,self.i,self.u
        spread=v==20
        times=[runs[k+3*int(spread)]['medianUs'] for k in (0,2,1)]
        self.s['stats']=times
        for j,t in enumerate(times):
            x=-2.69
            y=1.76-j*1.78
            self.cube(x+2.11,y,.32,4.22,.88,.28,DARK)
            length=t*.075
            if i==78 and j==2:length=0.
            if (i,j) in ((78,1),(79,2)):length*=u
            self.cube(x+length/2,y,-.35,length,.7,.54,(GOLD,PINK,BLUE)[j])
            self.mark((x+length,y,-.35))
            if i==80:self.dot((x+4.18*u,y,-.87),WHITE,.084)
    def overlap(self):
        for j,t in enumerate((runs[0],runs[3])):
            y=1.1-2.2*j
            a,b,c=[(t[k]-6.5)*1.98 for k in ('p10','p90','medianUs')]
            self.bar((-4,y,.27),(4,y,.27),DIM)
            self.cube((a+b)/2,y,0,b-a,.6,.38,TEAL if not j else BLUE)
            self.bar((c,y-.58,-.28),(c,y+.58,-.28),GOLD,.051)
            self.mark((a,y,0),(c,y,0),(b,y,0))
            if self.i==85:self.dot((mix(a,b,self.u),y,-.78),WHITE)
        for t in (runs[0]['p10'],runs[0]['p90']):
            x=(t-6.5)*1.98
            self.bar((x,1.74,-.33),(x,-1.74,-.33),WHITE,.018)
    def budget(self):
        i,u=self.i,self.u
        if self.v==22:
            count=round(59*u)+1 if i==89 else 60
            for j in range(count):
                x=(j%10-4.5)*.82;y=(2.5-j//10)*.77
                self.cube(x,y,0,.72,.60,.47,GOLD if j==0 else BLUE)
            self.mark((-3.69,1.925,0),(x,y,0));self.s['stats']=[count]
            return
        frac=max(r['medianUs'] for r in runs)*60/1e6
        self.s['stats']=[frac]
        for j in range(2):
            y=1.18-2.36*j
            x=8.1*frac*(100 if j else 1)
            self.cube(0,y,0,8.1,.71,.32,DIM)
            self.cube(-4.05+x/2,y,-.29,x,.71,.32,GOLD)
            self.mark((-4.05+x,y,-.29))
        for x,z in [(-4.05,-4.05),(-3.969,4.05)]:self.bar((x,.75,0),(z,-.77,0),WHITE,.018)
    def error(self):
        i,u=self.i,self.u
        if self.v==24:
            x=1.2*sin(tau*self.local)
            self.bar((-1.2,0,0),(1.2,0,0),BLUE)
            for a in (-1.2,0,1.2):
                self.bar((a,.96,.2),(a,-.94,.2),DIM)
                self.mark((a,0,.2))
            self.paper((x,0,-.42),GOLD,1.3,tau*self.local)
            self.mark((x,0,-.42))
        else:
            for j,k in enumerate((0,2)):
                pt=PEAKS[k]
                diff=pt['x'][k]-pt['expected']
                y=1.18-2.36*j;x=-3.3+diff*.94
                self.bar((-3.3,y,0),(3.3,y,0),DIM)
                for a in range(8):
                    b=-3.3+.94*a
                    self.bar((b,y-.12,-.08),(b,y+.12,-.08),WHITE,.02)
                self.paper((-3.3,y,-.26),BLUE,.76,.4)
                self.paper((x,y,-.31),PALETTE[k],.76,.4)
                self.mark((-3.3,y,-.26),(x,y,-.31))
                if i==100+j:self.dot((mix(-3.3,x,u),y-.51,-.52),GOLD,.073)
                self.s['stats'].extend([pt['paper'],pt['frame'],diff])
    def fork(self):
        k=round(self.u*4) if self.i==7 else 4
        for j in range(5):
            self.card((j-2)*1.52,1.47,0,GOLD if k==j else DIM)
        for j in range(47):
            def wave(q):return (-3.56+7.12*q,-1.38+.81*sin(q*tau),.2)
            self.bar(wave(j/47),wave((j+1)/47),BLUE,.049)
        p=wave(self.local)
        self.dot(p,WHITE,.16);self.mark(p,((k-2)*1.52,1.47,0))

    def run(self):
        draw=(self.finish,self.fork,self.spin,self.spin,self.table,self.table,self.spin,self.curve,self.compare,
              self.compare,self.compare,self.crowd,self.crowd,self.crowd,self.desk,self.desk,self.copies,
              self.median,self.bars,self.bars,self.overlap,self.budget,self.budget,self.error,self.error,
              self.finish,self.finish)
        draw[self.v-1]()
        return self.s

def pose(i,t):
    if i not in VIEWS or not 0<=t<=TICKS[i]:raise ValueError((i,t))
    return Stage(i,t).run()

def testposes():
    for i,last in TICKS.items():
        for t in sorted({0,last//4,last//2,3*last//4,last}):yield pose(i,t)
