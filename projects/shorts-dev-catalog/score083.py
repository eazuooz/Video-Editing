"""083. The same world-space chest and receiver, seen head on and from above."""
from math import sin, cos, radians, pi
from gems083 import ARCH, DIRECT, START, END, between, throw, levels, position

SCENES = [(2,3),(4,6),(7,8),(10,12),(13,15),(16,17),(18,19),(20,22),(23,27),
          (28,29),(31,34),(35,37),(38,40),(42,44),(45,47),(48,50),(51,53),
          (54,56),(58,60),(61,62),(63,65),(67,69),(70,71)]
VIEWS = {i:v for v,(a,b) in enumerate(SCENES,1) for i in range(a,b+1)}
ENDS = {b for a,b in SCENES}
FAST = {4,5,11,13,18,21,23,31,37,39,42,43,45,46,48,51,52,54,55,59,60,61,62,63,64,65,68,69,70,71}
TICKS = {i:52 if i in FAST else 42 if i in (2,3,6,7,8,10,12,17,25,26,27,33,44,50,56,67) else 28 for i in VIEWS}
FLIGHTS = tuple(throw(i) for i in (17,8,4))
PATHS = ((START,(-4.,6.35,0.),(4.,6.35,0.),END),ARCH,
         (START,(-4.,2.4,0.),(4.,2.4,0.),END))

def flat(values):
    return [round(v,6) for p in values for v in p]

def blend(a,b,t):
    return tuple(between(x,y,t) for x,y in zip(a,b,strict=True))

def pose(i,t):
    last = TICKS[i]
    if not 0 <= t <= last:
        raise ValueError('Outside the line')
    v = VIEWS[i]
    lo,hi = SCENES[v-1]
    u = round(t/last,7)
    span = (i-lo+u)/(hi-lo+1)
    e = u*u*(3-2*u)
    # A single coordinate frame for measuring ratios. The camera comes around only for the depth test.
    pitch, yaw, scale, cx, cy = 10.,0.,91.,0.,2.62
    if v <= 2 or v>=19:
        pitch, yaw, scale = 18., -9.+span*15., 89.
    if v==4:
        cx = -0.48*(1-e) if i==10 else 0.48*sin(pi*u) if i==11 else 0.
        scale = 89.+abs(cx)*3
        pitch = 20.
    if v==20:
        pitch = 18+62*(e if i==61 else 1.)
        yaw = 0.
        cy = 2.62*cos(radians(pitch))
    if v==23:
        cx = (1.9*e if i==70 else 1.9+1.97*e)
        scale = 89+cx*14
        cy = 2.62-.355*cx
        pitch = 18+cx*5
        yaw = 6.
    lines = []
    dots = []
    gems = []
    marks = []
    def path(pts,hue,r=.035):
        lines.append(dict(xyz=flat(pts),hue=hue,r=r))
    def dot(p,hue,r=.138):
        dots.extend((*p,hue,r))
        marks.append(p)
    def gem(p,hue,size=.56):
        gems.extend((*p,hue,size))
        if size>.03: marks.append(p)
    def curve(ctrl,frac,hue,r=.038):
        if frac<=0:return
        path([position(frac*j/64,ctrl) for j in range(65)],hue,r)
    def nodes(which,hue,r=.14):
        for p in which: dot(p,hue,r)
    def draw_layer(row,ratio,hue,draw=True):
        for a,b in zip(row,row[1:]):
            x=between(a,b,ratio)
            path([a,b],0)
            if draw:path([a,x],hue,.057)
    def flight(points,q,key,ghost=False):
        curve(points,1,0,.018)
        curve(points,q,key,.04)
        if not ghost:gem(position(q,points),key)
    controls=ARCH
    ratio=.35
    bounce=0.
    phase=0
    if v==1:
        ratio=.04+.96*span
        for j,pts in enumerate(FLIGHTS):flight(pts,ratio,5+j)
    elif v==2:
        ratio=0 if i==4 else .49*u if i==5 else .49+.51*u
        for j in range(3):
            p=position(ratio)
            spread=(1-min(1.,max(0.,(u-.55)/.45))) if i==4 else 0.
            gem((p[0]+(j-1)*spread*.83,p[1]+.84*spread,p[2]),5+j)
        curve(ARCH,ratio,5)
    elif v==3:
        controls=DIRECT
        path(controls,0)
        n=2 if i==7 else 3+int(u>=.5)
        nodes([START,END,controls[1],controls[2]][:n],1,.16)
    elif v==4:
        dot(START,1,.18)
        if i>10:dot(END,1,.18)
        if i==12:path([START,END],0)
    elif 5<=v<=18:
        if i==13:controls=blend(DIRECT,ARCH,e)
        if i in range(16,24):ratio=.5
        if i==23:ratio=.5-.15*e
        if v==14:ratio=.35*(1-span)
        if v==15:ratio=.72*u if i==45 else .72+.28*u if i==46 else 1.
        if v==16:ratio=u if i==48 else 1.
        if v==18:ratio=.42*u if i==54 else .42+.58*u if i==55 else 1.
        parents,blue,green,gold=levels(ratio,controls)
        if v in (16,18):
            curve(controls,ratio,4)
            for k in range(5 if v==16 else 21):
                q=k/(4 if v==16 else 20)
                if q<=ratio:dot(position(q,controls),2 if v==16 else 1,.118 if v==16 else .08)
            if v==16 and ratio<1.:gem(gold[0],5,.46)
        else:
            nodes(parents,1,.146)
            if v==5 or i==16:
                path(parents,0)
                if i>=15:curve(controls,e if i==15 else 1.,4)
            elif i==17:
                draw_layer(parents[:2],.5*e,2)
                dot(between(START,controls[1],.5*e),2)
            elif v==7:
                for j in range(3):
                    f=min(1,max(0,u*3-j)) if i==18 else 1
                    if f:path([parents[j],between(parents[j],parents[j+1],f)],1)
            else:
                if v in (8,9,10):
                    for j,(a,b) in enumerate(zip(parents,parents[1:])):
                        path([a,b],0)
                        f=(e if i==20 else (1.-e if i==24 else 1.)) if i<25 or i>27 else max(0.,min(1.,i-25-j+e))
                        val=ratio*f
                        if f:
                            draw_layer([a,b],val,2)
                            dot(between(a,b,val),2,.165)
                else:
                    phase=3
                    if i in (31,32):phase=1
                    if i in (33,34,35,36):phase=2
                    if v==17:phase=min(3,1+int(span*3))
                    path(parents,0,.021)
                    nodes(blue,2)
                    draw_layer(blue,ratio*(e if i==33 else 1.),3,phase>=2)
                    if phase>=2:
                        g=[between(a,b,ratio*e)for a,b in zip(blue,blue[1:])] if i==33 else green
                        nodes(g,3,.157)
                        if i>=35:
                            draw_layer(g,ratio*(e if i==37 else 1.),4,phase>=3)
                        if phase==3:
                            p=between(*g,ratio*e) if i==37 else gold[0]
                            dot(p,4,.186)
                            if v==13:curve(controls,1,4,.023)
                            if v in (14,15):curve(controls,ratio,4,.049)
                            if i>=39 and v!=17:gem(p,5,.68*(.16+.84*e) if i==39 else .68)
    elif v in (19,20):
        ratio=.5
        for j,pts in enumerate(PATHS):
            f=(0 if i==58 else e if i==59 else 1.)
            pts=blend(ARCH,pts,f)
            if v==20:
                k=(j-1)*2.65*(e if i==61 else 1)
                pts=(START,(*pts[1][:2],k),(*pts[2][:2],k),END)
            if j!=1:
                nodes(pts[1:3],5+j,.118)
                path(pts,0,.018)
            flight(pts,.5,5+j)
    elif v==21:
        ratio=.56*u if i==63 else .56+.44*u if i==64 else u
        controls=FLIGHTS[0] if i!=65 else throw(17+int(8*u))
        path(controls,0)
        nodes(controls[1:3],1)
        flight(controls,ratio,5)
    else:
        ratio={67:.5,68:.38*u,69:.38+.38*u,70:.76+.24*u,71:1.}[i]
        for j,pts in enumerate(FLIGHTS):
            if i<71:flight(pts,ratio,5+j)
            else:
                q=min(1,u*1.58)
                if q<1:gem((4,1.-.35*q,0),5+j,.56*(1-q))
                bounce=max(0.,sin(pi*(u-.27)/.73))*.13
    if not marks:marks=[END]
    return dict(id=i,tick=t,view=v,step=t,progress=u,phase=phase,ratio=round(ratio,7),
                pitch=pitch,yaw=yaw,cx=cx,cy=cy,scale=scale,bounce=bounce,
                controls=flat(controls),check=flat([position(ratio,controls)]),
                lines=lines,dots=dots,gems=gems,marks=flat(marks))

def project(s,point):
    x,y,z=point
    x-=s['cx']
    pitch,yaw=radians(s['pitch']),radians(s['yaw'])
    dx=x*cos(yaw)-z*sin(yaw)
    dy=y*cos(pitch)+(x*sin(yaw)+z*cos(yaw))*sin(pitch)-s['cy']
    return 540+dx*s['scale'],535-dy*s['scale']

def testposes():
    for i,last in TICKS.items():
        for t in sorted({0,last//4,last//2,3*last//4,last}):
            yield pose(i,t)
