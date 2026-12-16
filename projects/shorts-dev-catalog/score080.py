"""The water show is an authored height curve. Its clock is independent of narration speed."""
from math import cos,sin,tau
from show080 import height,lookup,errors,FINE,COARSE

SCENES=[[3,5],[6,8],[11,13],[14,17],[18,21],[22,25],[26,28],[29,32],[35,37],[38,40],[41,43],[44,47],[48,50],[53,55],[56,59],[60,63],[64,66],[67,69],[70,73],[74,77],[78,80],[83,85],[86,88],[91,93],[94,97]]
VIEWS={i:v for v,(a,b) in enumerate(SCENES,1) for i in range(a,b+1)}
ENDS={b for a,b in SCENES}
LONG={3,4,5,7,13,16,17,19,22,24,25,27,28,32,36,37,39,40,43,49,50,53,54,55,57,59,61,63,66,68,71,73,75,76,77,79,80,83,84,85,87,88,91,92,93,95,97}
TICKS={i:48 if i in LONG else 30 for i in VIEWS}
GOLD,BLUE,PINK=0xffd649,0x48e4ff,0xff628b
DARK,WHITE,TEAL,DIM=0x13263d,0xf8faff,0x70eab4,0x487395
WORST=[errors(t)[1]for t in (COARSE,FINE)]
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
        self.s=dict(id=i,tick=t,view=v,pitch=0.,yaw=0.,focus=0.,scale=104.,progress=u,tracked=0,step=0,flags=0,
                    dots=[],lines=[],boxes=[],marks=[],stats=[],clock=0.,quantity=4)
    def mark(self,*points):
        for pt in points:self.s['marks'].extend(pt)
    def cube(self,x,y,z,w,h,d,c):
        if min(w,h,d)>0:self.s['boxes'].extend([x,y,z,w,h,d,c])
    def dot(self,p,c,r=.118):self.s['dots'].extend([*p,r,c])
    def bar(self,a,b,c,r=.04):self.s['lines'].extend([*a,*b,c,r])
    def read(self,t,fine=False):
        table=FINE if fine else COARSE
        k,f,h,l=lookup(table,t)
        self.s.update(clock=t,quantity=len(table)-1,step=k,stats=[t,height(t),h,l,k,f])
        return h,l
    def fountain(self):
        i,v,u=self.i,self.v,self.u
        # Up/down-steps of the show, not a physical extrapolation.
        t={3:u*.65,4:.65+u*.35,5:1+u*.5,11:0.,12:0.,13:1.5*u,
           38:1.,39:1+.5*u,40:1.5,83:0.,84:u,85:1+.25*u,86:1.25+.25*u,
           87:1.5,88:1.5+2*u,91:3.5+u*.39,92:3.89+.11*u,93:4.}.get(i,0.)
        h,l=self.read(t,v>=22)
        late=v in (1,10)
        lit=v==24 and i>=92 and t==4.
        hidden=v==3
        self.s.update(flags=1+2*late+4*lit+8*hidden,focus=.92,scale=111.,pitch=14.,yaw=mix(-13,12,self.local))
        self.mark((0,l,0))
        if not hidden:self.mark((.43,h if late else l,0))
        self.s['tracked']=len(self.s['marks'])//3
        for j in range(4):
            self.bar((1.92,j,0),(2.18,j,0),WHITE if j==round(l) else DIM,.035)
        self.bar((2.05,0,.12),(2.05,3,.12),DIM,.023)
        self.bar((.2,l,0),(2.05,l,0),BLUE,.016)
        self.dot((2.05,l,0),BLUE,.085)
        if late and l>h+.06:
            self.bar((-.85,h,0),(-.85,l,0),GOLD,.027)
            for y in h,l:self.bar((-.97,y,0),(-.74,y,0),GOLD,.032)
        if v==3:
            self.bar((-1.85,0,0),(0,0,0),WHITE,.022)
            self.dot((-1.85,0,0),GOLD,.11)
        if lit:self.mark((0,-1.02,-1.9))
    def ledger(self):
        i,v,u=self.i,self.v,self.u
        if v==2:t={6:1.,7:1+.5*u,8:1.5}[i]
        elif v==7:t={26:4*u,27:4*u,28:4.}[i]
        else:t={29:u,30:1+u,31:2-.5*u,32:1.5}[i]
        h,l=self.read(t)
        for j in range(5):
            x=(j-2)*1.63
            col=TEAL if j==t or v==7 and j<=t else DIM
            self.cube(x,1.24,.1,1.47,.85,.18,col)
            self.cube(x,.23,.1,1.47,.94,.19,WHITE if col==TEAL else 0x739ab3)
        if v==7:
            for j in range(64):
                def p(f):return ((f-2)*1.63,-2.52+height(f)*.55,0)
                self.bar(p(j/16),p((j+1)/16),BLUE,.034)
            for j in range(int(t)+1):self.dot(p(j),TEAL,.093)
            at=p(t)
            self.bar(at,(at[0],-.45,.02),GOLD,.018)
            self.dot(at,GOLD,.12)
        else:
            at=((t-2)*1.63,-1.,0)
            self.bar((-3.26,-1.,.1),(3.26,-1.,.1),DIM,.028)
            for j in range(5):self.dot(((j-2)*1.63,-1.,0.),WHITE,.066)
            self.dot(at,GOLD,.138)
            if v==2:
                for x,y,c in [(h,-1.69,GOLD),(l,-2.43,BLUE)]:
                    self.bar((-1.6,y,0.),(-1.6+x,y,0.),c,.063)
                    self.dot((-1.6+x,y,0),c,.135)
        self.mark(at)
    def graph(self):
        i,v,u=self.i,self.v,self.u
        t={
          14:u,15:1+u,16:1.15*u,17:1.15+.85*u,18:0,19:4*u,20:4*u,21:2*u,
          22:2*u,23:2,24:2+2*u,25:1.2+1.6*u,
          35:1.,36:1+.96*u,37:1.96+.04*u,
          41:1.+u,42:1+.5*u,43:1.5,44:1,45:1.5,46:1.5,47:1.5,48:1.5-.25*u,49:1.25,50:1.+u,
          53:1+u,54:1+u,55:1+u,56:1+u,57:1+u,58:1.,59:1.+.5*u,
          60:1.+.5*u,61:1.5,62:1.5,63:1.5,64:1.5,65:1.5,66:1+u,
          67:1.+u,68:1.+u,69:1.+u,70:4*u,71:4*u,72:1+.5*u,73:1.5,
          74:1.5,75:1.5+.31*u,76:4*u,77:WORST[1][0]*u/60,
          94:1+u,95:1+.5*u,96:1+u,97:2.+1.6*u
        }[i]
        fine=i>=66
        h,l=self.read(t,fine)
        true=height(t)
        focus=v in (11,12,13,14,15,16,17,18)
        # Focus on the 1-to-2-second interval to make the 25 cm difference readable.
        def p(x,y,z=0):
            return ((x-1.5)*5.15,(y-2)*1.86,z) if focus else ((x-2)*1.62,(y-1.5)*1.29,z)
        a,b=(1,2) if focus else (0,4)
        bottom=1 if focus else 0
        self.bar(p(a,bottom,.39),p(b,bottom,.39),DIM,.035)
        self.bar(p(a,bottom,.39),p(a,3,.39),DIM,.035)
        for j in range(a,b+1):
            x,y,z=p(j,bottom,.3)
            self.bar((x,y-.10,z),(x,y+.10,z),WHITE,.025)
        for j in range(bottom,4):
            self.bar(p(a,j,.5),p(b,j,.5),DIM,.014)
        table=FINE if fine else COARSE
        def path(fn,begin,end,c,z=.02,r=.032,step=24):
            if end<=begin:return
            for j in range(step):
                left=mix(begin,end,j/step);right=mix(begin,end,(j+1)/step)
                self.bar(p(left,fn(left),z),p(right,fn(right),z),c,r)
        if v==4:
            path(lambda x:x,0,t,WHITE,.1,.032,8)
            for j in range(9):
                if j/4<=t:self.dot(p(j/4,j/4),WHITE,.054)
        if v==9:
            for j in range(4):
                self.bar(p(j,COARSE[j][1]),p(j+1,COARSE[j][1]),GOLD,.045)
                for k in range(1,9,2):
                    self.dot(p(j+1,mix(COARSE[j][1],COARSE[j+1][1],k/9)),DIM,.033)
            self.dot(p(t,h,-.22),GOLD,.15)
            self.mark(p(t,h,-.22))
            return
        curve=v in (5,6,15,16,17,18,19,20,25) or v==4 and i>=16
        if curve:
            end=t if i in (16,17,19,22,24,56,68) else b
            if i==23:end=2
            if i not in (18,20):path(height,a,end,PINK,.06,.047,60)
        if v in (11,12,13,14,15,16,17,18,19,20,25):
            if i in (64,65,66,67,68,69):path(lambda x:lookup(COARSE,x)[3],1,2,DIM,.12,.042,1)
            if i==66:
                path(lambda x:lookup(FINE,x)[3],1,1+u,BLUE,-.05,.036,32)
            elif i not in (67,68):
                path(lambda x:lookup(table,x)[3],a,t if i in (41,53,69,71,94) else b,BLUE,-.04,.045,64 if fine else 8)
        if v!=4:
            for x,y in table:
                if a<=x<=b and (i not in (22,24,66,67,68,69,71,94) or x<=t) and i not in (18,20):
                    self.dot(p(x,y,-.09),TEAL,.08 if fine else .11)
        if v==13:
            for j in (1,2,3):self.dot(p(1+j/4,1+j/2,-.15),WHITE,.09)
        vertical= true if v in (5,6) or v==4 and i>=16 else t if v==4 else l
        if i in (18,20):vertical=0.
        if i in (67,68):vertical=true
        if i==42:vertical=1.
        if i==43:vertical=1+u
        if i==45:vertical=1.
        if i==46:vertical=1+u
        if i==49:vertical=1+.5*u
        if i==48:vertical=1.
        if v==12:
            rise={44:0,45:0,46:u,47:1}[i]
            self.cube(-3.21,-.93,.0,.34,1.86,.22,DIM)
            if rise:self.cube(-3.21,-1.86+.93*rise,0,.34,1.86*rise,.23,BLUE)
        x,y,z=p(t,vertical,-.28)
        self.bar((x,p(0,bottom)[1],-.15),(x,y,-.15),GOLD,.025)
        if focus:self.bar(p(1,vertical,-.13),(x,y,-.13),GOLD,.025)
        self.dot((x,y,z),GOLD,.148)
        self.mark((x,y,z))
        if v in (15,16,17,18,19,20,25) and i not in (67,68):
            self.bar(p(t,vertical,-.15),p(t,true,-.15),WHITE,.024)
            self.dot(p(t,true,-.15),PINK,.118)
            self.mark(p(t,true,-.15))
        if v==25 and i>=96:
            for j in range(24):
                def q(k):return x+.225*cos(tau*k/24),y+.225*sin(tau*k/24),-.24
                self.bar(q(j),q(j+1),GOLD,.029)
        if v==4 and i>=16:self.dot(p(t,t,-.18),WHITE,.094)
    def errorbars(self):
        i,u=self.i,self.u
        self.read(WORST[int(i==80)][0]/60,i==80)
        for j,(f,val)in enumerate(WORST):
            width=val*20*(u if i==79+j else 1. if i>79+j else 0.)
            y=1.05-2.1*j
            self.cube(0,y,.4,6,.52,.16,DIM)
            self.cube(-3+width*.5,y,0,width,.52,.24,BLUE if j else PINK)
            self.mark((-3+width,y,-.12))
        self.s['stats'].extend([val*100 for f,val in WORST])
    def run(self):
        if self.v in (1,3,10,22,23,24):self.fountain()
        elif self.v in (2,7,8):self.ledger()
        elif self.v==21:self.errorbars()
        else:self.graph()
        return self.s

def pose(i,t):
    if i not in VIEWS or not 0<=t<=TICKS[i]:raise ValueError((i,t))
    return Stage(i,t).run()

def testposes():
    for i,last in TICKS.items():
        for t in sorted({0,last//4,last//2,3*last//4,last}):yield pose(i,t)
