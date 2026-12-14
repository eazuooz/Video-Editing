"""Ticket motion and first-hit distributions for thirteen experiments in Unity."""
import math
from tickets053 import experiment, TARGET

DATA=experiment()
C=DATA['increasing']['start']
SCENES=[[3,4,5,6],[7,8,9,10],[11,12,13,14],[19,20,21,22],[23,24,25],[26,27,28],
        [31,32,33],[34,35,36],[39,40,41],[42,43,44,45],[46,47,48],[49,50,51],[52,53]]
VIEWS={i:v for v,lines in enumerate(SCENES,1) for i in lines}
TICKS={i:48 for i in VIEWS}
TICKS.update({5:84,7:96,9:150,11:108,23:102,33:110,34:90,36:84,46:108,51:90,52:92})

ENDS={lines[-1] for lines in SCENES}
CLOCK=set()
GAME=set(range(1,56))-set(VIEWS)

def view(i):
    return VIEWS[i]

def span(i):
    return (0,TICKS[i])

def ramp(t,a=0.,b=1.):
    x=max(0,min(1,(t-a)/(b-a)))
    return x*x*(3-2*x)

def stage(total,u):
    at=min(total-1,int(total*u))
    return at,total*u-at

def piece(s,kind,x,y,z,w,h,color,tilt=0):
    s['pieces'].append(dict(kind=kind,x=round(x,4),y=round(y,4),z=round(z,4),w=round(w,4),
                            h=round(h,4),color=color,tilt=round(tilt,4)))

RED,BLUE,GOLD,MINT,EMPTY,INK,WHITE=0xf66560,0x40acff,0xffc436,0x54ebbb,0x375474,0x101f38,0xfff3cf

def ticket(s,x,y,best,amt=1,tilt=0,z=-24,size=1):
    if amt>.005:
        piece(s,2 if best else 1,x,y,z,158*size*amt,204*size*amt,GOLD if best else 0x79cdeb,tilt)

def tray(s,x,y,width,height):
    piece(s,0,x,y,0,width,height,0)

def show_slots(s,num,marked,good=-1):
    for k in range(num):
        piece(s,3,(k-(num-1)/2)*105,-301,-26,66,66,
              GOLD if k==good else RED if k<marked else EMPTY)

def with_return(s,i,t):
    tray(s,0,100,856,253)
    for j in range(4):
        piece(s,4,-309+206*j,100,-8,165,215,EMPTY)
    struck=0
    active=-1
    drift=0; tween=0; swap=0
    if i in (3,5):
        active=0
        drift=math.sin(math.pi*ramp(t,0,.68))
        tween=ramp(t,.68,.96)
    if 7<=i<=10:
        start={7:0,8:2,9:3,10:8}[i]
        count={7:2,8:1,9:5,10:0}[i]
        k,u=stage(count,t) if count else (0,0)
        swap=start+k
        if count:
            drift=math.sin(math.pi*ramp(u,0,.7))
            tween=ramp(u,.7,1)
        struck=swap+int(u>=.32)
        active=[0,1,2,0,2,1,0,1][swap] if count else -1
        show_slots(s,8,struck)
    if 11<=i<=14:
        k,u=stage(4,t) if i==11 else (3,1)
        active=k
        drift=math.sin(math.pi*ramp(u)) if k<3 else ramp(u)*.60
        struck=min(3,k+int(u>=.35)) if i==11 else (3 if i==12 and t<.38 else 0)
        s['win']=int(k==3 and u>=.48)
        if i==12:drift*=1-ramp(t,.2,.85)
        if i>=13:drift=0
        show_slots(s,4,struck,3 if s['win'] and (i==11 or (i==12 and t<.38)) else -1)
    elif i<7:
        show_slots(s,4,0)
    s['miss']=struck
    for j in range(4):
        # Rotate all four positions between attempts. The chosen ticket stays blank.
        if i in (4,5,6):swap=1 if i in (4,5) else 2
        p=(j+swap)%4; dest=(p+1)%4
        x=-309+206*(p+(dest-p)*tween)
        lift=drift if j==active else 0
        arc=math.sin(math.pi*tween)
        y=100-199*lift+(95 if p==3 else -45)*arc
        size=1+.13*math.sin(math.pi*t) if i==4 and j==3 else 1
        ticket(s,x,y,j==3,size,12*lift+arc*(-14 if p==3 else 5),-24-90*lift-(180 if p==3 else 24)*arc)
    s['chance']=1 if i==11 and s['win'] else TARGET

def bag(s,i,t):
    if i>=26:
        tray(s,-242,45,405,211);tray(s,242,45,405,211)
        for x,col in [(-242,MINT),(242,GOLD)]:piece(s,4,x,175,-24,425,19,col)
        visible=1+int(3*ramp(t,0,.9)) if i==26 else 4+int(4*ramp(t,0,.9)) if i==27 else 8
        for k in range(visible):
            x=-242+456*(k//4)+99*(k%4-1.5)
            ticket(s,x,45,k in (0,7),size=.56)
        shown=round(6*ramp(t,0,.86)) if i==28 else 0
        for k in range(shown):
            x=-242+456*((k+1)//4)+99*((k+1)%4-1.5)
            piece(s,3,x,-126,-40,56,56,RED)
        s['miss']=shown
        return
    tray(s,0,110,866,265)
    shift=0
    if i<23:shift=i-20+ramp(t,.12,.72) if i>=20 else 0
    if i==23:shift=3+ramp(t,0,.34)
    fresh=i>23 or (i==23 and t>.55)
    if fresh:shift=0
    s['left']=4-int(shift+.5)
    s['chance']=1/max(1,s['left']) if s['left'] else 0.
    for j in range(4):
        x=-309+206*j
        piece(s,4,x,110,-8,165,215,EMPTY)
        dis=min(1.,max(0.,shift-j))
        swell=ramp(t,.55,.95) if fresh and i==23 else 1.
        if i==24:
            wave=ramp(t,.05,.94)
            x=x*(1-2*wave)
            lift=math.sin(math.pi*wave)
            ticket(s,x,110+lift*(j-1.5)*51,j==1,1,0,-24-52*j*lift)
        else:
            best=j==(2 if i==25 else 1 if fresh else 3)
            ticket(s,x,110-304*dis,best,swell,dis*6,-24-math.sin(math.pi*dis)*70)

def rail(s,y,chance,col):
    piece(s,4,0,y,0,820,88,EMPTY)
    piece(s,4,410*(chance-1),y,-22,820*chance,84,col)
    for j in range(11):
        piece(s,4,-410+j*82,y-62,-22,4,24,WHITE)

def chances(s,i,t):
    if i<35:
        a=C; h=.76
        if i==32:h=.72
        if i==33:
            a*=1+ramp(t,.16,.42)+ramp(t,.61,.89)
            h=.72-.22*ramp(t,.42,.58)
        if i==34:
            a*=3-2*ramp(t,.6,.86)
            h=.50-.35*ramp(t,0,.4)
            s['win']=int(.4<=t<.6)
        y=65;rail(s,y,a,GOLD)
        if i<34 or t<.60:
            piece(s,3,820*(h-.5),y+136,-58,69,69,MINT if s['win'] else RED)
            piece(s,4,820*(h-.5),y,-58,6,132,MINT if s['win'] else WHITE)
        if s['win']:ticket(s,0,-184,True,size=.66)
        s['chance']=a
    else:
        top=TARGET
        bot=TARGET
        if i in (35,36):bot=C+(TARGET-C)*ramp(t,.06,.72) if i==35 else TARGET*(1+ramp(t,0,.32)+ramp(t,.45,.9))
        if i in (39,40):bot=TARGET
        if i==41:bot=TARGET+(C-TARGET)*ramp(t,.1,.8)
        rail(s,125,top,RED);rail(s,-92,bot,BLUE)
        s['chance']=bot

def marbles(s,i,t):
    for j in range(16):
        col=j%4; row=j//4
        x=-335+101*col;y=150-101*row
        first=j<4
        second=j in (4,8,12)
        if first or second:
            event=43 if first else 44
            u=ramp(t,.04,.88) if i==event else int(i>event)
            n=col if first else row-1
            x+=(107+n*95-x)*u
            y+=((139 if first else -91)-y)*u+60*math.sin(math.pi*u)
            color=GOLD if u>.5 else RED
        else:color=RED
        piece(s,3,x,y,-35-(j%4)*6,72,72,color)
    s['left']=16-(4 if i>43 or i==43 and t>.5 else 0)-(3 if i>44 or i==44 and t>.5 else 0)
    s['win']=16-s['left']

def graph(s,i,t):
    if i==53:
        for j,color in enumerate((RED,BLUE)):
            rail(s,113-214*j,.04+.96*ramp(t,.1,.65),color)
        s['chance']=4
        return
    line=i==51
    s['lines']=int(line)
    bottom=-190
    for y in (0,225,450):
        piece(s,4,0,bottom+y,12,900,4,EMPTY if y else WHITE)
    for col,(name,color) in enumerate((('constant',RED),('increasing',BLUE))):
        dist=DATA[name]
        for k,p in enumerate(dist['first']+[dist['tail']]):
            x=-408+68*k
            if line:
                if k==12:continue
                xx=x+34
                amp=TARGET if col==0 else min(1,C*(k+1))
                py=bottom+450*amp
                if k/12<=t or not col:
                    piece(s,3,xx,py,-38-18*col,20,20,color)
                    if k:
                        prev=bottom+450*(TARGET if col==0 else C*k)
                        piece(s,5,xx-68,prev,-36-18*col,68,py-prev,color)
                continue
            if i==46:p*=ramp(t,.03*k,.03*k+.39)
            dim=i in (47,48) and (k<8 or col!=i-47)
            dim|=i==49 and (k not in (2,3) or col!=1)
            dim|=i==52 and (k!=1 or col!=0) and t<.56
            if p>.000001:
                height=1800*p
                piece(s,4,x+(-15 if col==0 else 15),bottom+height/2,-16,26,height,EMPTY if dim else color)
    if i in (47,48):
        # The original tail is too small at phone width. Keep it intact, then
        # show its total under the same 0-12% scale for both runs.
        for j,name in enumerate(('constant','increasing')):
            fraction=DATA[name]['afterEight']/.12
            y=216-89*j
            piece(s,4,140,y,-70,533,49,INK)
            if j==0 or i==48:
                piece(s,4,140+266.5*(fraction-1),y,-90,533*fraction,44,RED if j==0 else BLUE)
    if i in (47,48,49):
        a,b=(8,12) if i<49 else (2,3)
        piece(s,4,-408+34*(a+b),bottom-16,-20,68*(b-a+1),12,GOLD)
    s['chance']={47:DATA['constant']['afterEight'],48:DATA['increasing']['afterEight']}.get(i,0)

def pose(i,tick):
    if not 0<=tick<=TICKS[i]:raise ValueError((i,tick))
    v=view(i)
    t=tick/TICKS[i]
    s=dict(id=i,view=v,tick=tick,miss=0,left=4,win=0,lines=0,chance=0.,pieces=[])
    if v<=3:with_return(s,i,t)
    elif v<=6:bag(s,i,t)
    elif v<=9:chances(s,i,t)
    elif v==10:marbles(s,i,t)
    else:graph(s,i,t)
    return s

def testposes():
    for i,d in TICKS.items():
        ticks={0,d//4,d//2,3*d//4,d}
        if i in (7,9,11,23,33,34,44,46,51):ticks.update(range(0,d+1,10))
        for k in sorted(ticks):
            yield pose(i,k)
