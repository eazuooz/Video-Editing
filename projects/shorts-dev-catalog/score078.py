"""078. Match the same physical point in an overhead, side, and forward view."""
from math import cos, sin, radians
from receiver078 import floor_sample
from sight078 import observe,segment,fan,FLOOR,LAMP
from snack078 import LOW,HIGH,TARGET,CRATE

SCENES=[(3,5),(6,8),(11,14),(15,18),(19,22),(23,26),(29,31),(32,34),
        (35,38),(39,42),(45,47),(48,51),(52,55),(58,61),(62,65),(66,68),
        (69,72),(73,76),(79,80),(81,84)]
VIEWS={i:v for v,(a,b) in enumerate(SCENES,1)for i in range(a,b+1)}
ENDS={b for _,b in SCENES}
LONG={4,14,23,31,41,45,48,58,59,63,70,73,79,81,83}
TICKS={i:72 if i in LONG else 44 for i in VIEWS}
TICKS.update({59:45,63:35,73:70})
EYE,PLANE,FAN,WALL,RAY,LAMP_ON,GROUND,GRID,THREAD,DIM=range(10)

def camera(i,u):
    # Keep both halves of a split tied to one world-space observation.
    if i==59:return LOW+.45*u
    if i in (60,61,62):return 2.05
    if i==63:return 2.05+.35*u
    if 64<=i<=72:return HIGH
    if i==73:return HIGH+.70*u
    if 74<=i<=76:return LAMP
    if i==79:return HIGH-.8*u
    if i in (80,81,82):return LOW
    if i==83:return LOW
    if i==84:return LOW+1.5*u
    return LOW

def pose(i,t):
    if i not in VIEWS or not 0<=t<=TICKS[i]:raise ValueError((i,t))
    p=t/TICKS[i];u=p*p*(3-2*p)
    eye=round(camera(i,p if i in (59,63,73) else u),2)
    v=VIEWS[i]
    lamp=v in (2,18) or i>=69 and i<=72 or i>=83
    behind=observe(eye)
    floor=floor_sample(eye)
    origin=(0.,eye,0.)
    hit=segment(eye,TARGET)
    split=i in (5,7,8,30,31) or 32<=i<=42 or 50<=i<=55 or 58<=i<=76 or i>=81
    pitch,yaw,focus,scale,centre=(0.,-90.,1.2,99.,325.) if split else (17.,-72.,1.08,100.,480.)
    marks=[origin,TARGET]
    if i==3:pitch,yaw,focus,scale=59+15*u,-62.,.65,95.
    if i==4:pitch,yaw,focus,scale=74-68*u,-62-25*u,.65+.55*u,95.
    if v==2 and not split:pitch,yaw=11.,-75.
    if v in (3,4,5):
        pitch,yaw,scale,focus=90.,-90.,68.,1.
        marks=[origin,(0.,eye,4. if v==4 else 6.)]
    if v==6 and i==23:pitch,yaw,scale=90*(1-u),-90.,68.+31*u
    if i in (24,25,26):pitch,yaw,scale=0.,-90.,99.
    if i in (35,36,37,38):
        pitch,yaw,scale=27.,-66.,84.
    if 69<=i<=76 or i>=83:
        pitch,yaw,focus,scale,centre=14.,-78.,1.35,96.,323.
    if v==7 and not split:pitch,yaw=35-31*u,-60-30*u
    if v==11:
        pitch=53.-30*u if i==45 else 23.
        yaw=-53.+20*u if i==45 else -33.
        scale=106.+28*u if i==45 else 134.
        marks=[TARGET,(0.,1.2,3.)]
    if v==12 and not split:pitch,yaw=12.-10*u,-79.-10*u
    if i>=26 and v not in (11,19):marks.append(hit)
    if i in (35,36,37,38):marks.append((0.,1.,3.)if i==35 else (-3.2,0.,8.))
    if 66<=i<=76 or i in (83,84):marks.append(FLOOR)
    if v==19:pitch,yaw=30+16*u,-74.
    bits=[not lamp,32<=i<=38 or 48<=i<=51,13<=i<=24,15<=i<=18,
          i in (5,6,7,8,26,30,31) or 48<=i<=76 or i>=81,lamp,66<=i<=76 or i>=83,
          33<=i<=42,48<=i<=51,39<=i<=42 or 50<=i<=55 or 73<=i<=76]
    fanlines=[]
    if bits[FAN]:
        for j,(x,y,z) in enumerate(fan(eye,bits[WALL])):
            f=min(1,max(0,17*u-j)) if i==14 else (0. if i==13 else 1.)
            fanlines.extend([x*f,y,z*f])
    stats=[eye,behind.xy[1],round(behind.nearest,6),int(behind.visible),floor.xy[1],
           round(floor.nearest,6),int(floor.visible),round(hit[2],6)]
    return dict(id=i,tick=t,view=v,progress=u,eye=eye,pitch=pitch,yaw=yaw,focus=focus,scale=scale,
                centre=centre,split=split,flags=sum(1<<j for j,b in enumerate(bits) if b),step=int(10*p),
                marks=[a for pt in marks for a in pt],stats=stats,fan=fanlines,
                stop=list(hit),floorStop=list(segment(eye,FLOOR)))

def project(m,point):
    a,b=radians(m['pitch']),radians(m['yaw'])
    x,y,z=point
    z-=2.33
    return (540+(x*cos(b)-z*sin(b))*m['scale'],
            m['centre']-((y-m['focus'])*cos(a)+(x*sin(b)+z*cos(b))*sin(a))*m['scale'])

def testposes():
    for i,last in TICKS.items():
        stride=1 if i in (59,63,73) else (6 if i in LONG else 8)
        for t in sorted({*range(0,last+1,stride),last//2,last}):yield pose(i,t)
