"""Stage directions for 081. The 60 Hz clock measures contact separately from narration."""
from math import cos,sin,pi
from beat081 import from_frame,PER_FRAME

SCENES=[[3,6],[9,10],[11,13],[14,17],[18,20],[21,23],[26,28],[29,31],[32,34],
        [35,37],[38,41],[42,44],[47,49],[50,54],[55,58],[59,61],[62,64],[67,68],
        [69,71],[72,75],[76,78],[79,81],[82,84],[85,86],[89,90],[91,92],[93,95],[96,98]]
VIEWS={i:v for v,(a,b) in enumerate(SCENES,1) for i in range(a,b+1)}
ENDS={b for a,b in SCENES}
# Each pair is the first and last frame of the experiment, inclusive. A live
# presentation advances exactly one simulation frame per displayed frame.
LIVE={6:(54,90),18:(54,90),22:(54,90),29:(0,60),31:(0,60),49:(54,72),
      61:(54,90),64:(54,90),70:(81,90),86:(81,120),95:(54,90),98:(54,90)}
SLOW={3:(32,54),4:(54,68),5:(68,82),9:(0,21),10:(21,30),11:(50,60),12:(60,72),
      13:(72,90),14:(54,69),15:(69,77),16:(77,80),17:(80,90),21:(54,69),
      26:(0,24),27:(24,42),28:(42,60),30:(0,30),32:(0,30),33:(30,50),34:(50,60),
      35:(0,60),36:(60,69),38:(0,30),39:(30,69),40:(0,60),41:(60,69),42:(69,90),
      47:(54,60),48:(60,69),50:(60,90),51:(69,80),52:(80,90),53:(90,69),54:(69,90),
      55:(30,60),56:(60,90),57:(60,90),58:(69,90),59:(60,69),60:(69,90),
      62:(69,75),63:(75,90),67:(75,84),68:(84,89),69:(77,89),
      76:(60,72),77:(72,75),78:(75,90),79:(75,76),80:(90,120),81:(76,91),
      82:(80,89),83:(90,120),84:(89,120),85:(89,104),89:(50,54),90:(54,60),
      91:(60,68),92:(68,72),93:(72,78),94:(78,86),96:(54,70),97:(70,78)}
TRACK={11,12,14,15,16,18,21,22,23}
RADIO={2,7,8,9}
LIGHTS={25,26,27}
TICKS={i:b-a if i in LIVE else 30 for i in VIEWS for a,b in [LIVE.get(i,(0,30))]}
BLUE,GOLD,MINT,INK,PALE,PINK=0x56defa,0xffc536,0x5fffc2,0x13253f,0xe9faff,0xff7298

def schedule(i):
    view=VIEWS[i]
    left,right=60,69
    if view==17:right=75
    if view in (18,19,20):left,right=89,89
    if view==21:left,right=75,75
    if view==22:left,right=75,76
    if view in (23,24):left,right=89,89
    t1=from_frame(left,view not in (18,19,20)).target//PER_FRAME
    t2=from_frame(right,view not in (18,19,20)).target//PER_FRAME
    if view==5:t2=right+30
    if view==23:t1=90
    return left,right,t1,t2

def time_pair(i,t):
    if i in LIVE:return LIVE[i][0]+t
    if i in SLOW:
        a,b=SLOW[i]
        return a+round((b-a)*t/TICKS[i])
    return {19:90,20:90,23:90,37:69,43:90,44:90,71:90,72:89,73:89,74:90,75:90}[i]

def fraction(f,a,b):return max(0.,min(1.,(f-a)/(b-a)))
def path(k,u):
    # The two lights run on different rails with one common terminus.
    x=k*2.62*(1-u)
    y=.94+(1.06 if k<0 else -.49)*sin(pi*u)
    return x,y,-.16-.3*sin(pi*u)

def pose(i,t):
    if i not in TICKS or type(t)!=int or not 0<=t<=TICKS[i]:raise ValueError((i,t))
    v=VIEWS[i];frame=time_pair(i,t)
    a,b,l,r=schedule(i)
    f1,f2=(89,90) if v==20 else (frame,frame)
    p,q=fraction(f1,a,l),fraction(f2,b,r)
    mode=2 if v in RADIO else 3 if v in LIGHTS else 1 if v in TRACK and i not in (57,61,81) else 0
    pulse=max(0.,1.-(frame%30)/7)
    marks=[];lines=[];boxes=[];dots=[]
    def line(start,end,col,radius):
        if start!=end:lines.extend([*start,*end,col,radius])
    def dot(xyz,col,radius):dots.extend([*xyz,radius,col])
    def mark(p):marks.extend(p)
    # Front face of each palm. Unity derives these points independently.
    if mode==0:
        for x,u,f in [(-1.5,p,f1),(1.5,q,f2)]:
            bounce=.054*cos(f*pi/15)
            gap=.89*(1-u**1.65)
            for k in (-1,1):mark((x+k*gap,1.29+bounce+.15*sin(pi*u),-.76-.10*u))
    if mode==1:
        # Fixed time ruler, displayed from 0 through 2s.
        beams=[(-1,a,l,BLUE),(1,b,r,GOLD)]
        if v==11:beams=[(-1,0,30,BLUE),(1,0,69,GOLD)]
        for k,press,goal,c in beams:
            y=1.54 if k<0 else .54
            lo=-2.64+press*.044;hi=-2.64+goal*.044
            line((-2.64,y,.04),(2.64,y,.04),0x395a74,.055)
            line((lo,y,0),(hi,y,0),c,.079)
            for j in range(0,121,30):
                x=-2.64+j*.044
                line((x,y-.16,.12),(x,y+.16,.12),0x87a3b0,.021)
            for j in range(press,goal):
                x=-2.64+j*.044
                if (v==11 and j%30==0) or (v!=11 and (j%3==0 or v in (15,18,21,22,23))):
                    line((x,y-.095,-.096),(x,y+.095,-.096),INK,.010)
            line((hi,y-.22,.1),(hi,y+.22,.1),MINT,.034)
            dot((lo,y,-.146),c,.105)
            top=(-2.64+frame*.044,y,-.26)
            dot(top,PALE,.106)
            mark(top)
        x=-2.64+frame*.044
        line((x,.24,-.16),(x,1.85,-.16),PALE,.018)
    if mode==2:
        if v==2:
            for r0,c in ((.36,PALE),(1.04-.68*frame/30,MINT)):
                def xy(j):return 1.31+r0*cos(pi*j/32),1+r0*sin(pi*j/32),-.2
                for j in range(64):line(xy(j),xy(j+1),c,.037)
            mark(xy(0))
        else:
            mark((-.981,1.22,-.53));mark((.981,1.22,-.53))
    if mode==3:
        for k,u,col in [(-1,p,BLUE),(1,q,GOLD)]:
            for j in range(36):
                line(path(k,j/36),path(k,(j+1)/36),col if (j+1)/36<=u else 0x547294,.059)
            pos=path(k,u)
            dot(pos,col,.213);mark(pos)
            dot((pos[0],pos[1],pos[2]-.158),PALE,.091)
        if min(p,q)==1:
            for j in range(8):
                x=cos(j*pi/4);y=sin(j*pi/4)
                line((.34*x,.94+.34*y,-.4),(.61*x,.94+.61*y,-.4),MINT,.046)
    # C# receives the press and target frames, solving the arms from the clock.
    return dict(id=i,tick=t,view=v,step=frame,flags=mode,quantity=30,tracked=4 if mode==0 else 0,
        progress=t/TICKS[i],pitch=6 if mode==0 else 0,yaw=0,scale=160 if mode==0 else 169,
        focus=1.42 if mode==0 else 1.12,clock=frame/60,
        dots=dots,lines=lines,marks=marks,boxes=boxes,
        stats=[a,b,l,r,f1,f2,p,q,pulse,30/(l-a),30/(r-b)])

def testposes():
    for i,last in TICKS.items():
        for t in sorted({0,last//4,last//2,3*last//4,last}):yield pose(i,t)
