"""082. All the views use one set of lanes. Coordinates are in metres."""
from math import cos,sin,radians
from herd082 import (NARROW,WIDE,OPEN,LENGTH,STRIDE,START,END,ORDER,formation,
                     travel,triangles,counts,X_STEP,TURN,STRAIGHT,direct,at)

SCENES=[(2,4),(5,7),(8,9),(10,12),(14,15),(16,17),(18,22),(23,25),
        (26,27),(28,30),(31,34),(36,37),(38,39),(40,42),(43,44),(46,48),
        (49,50),(51,54),(56,58),(59,60),(61,63),(64,66),(68,70),(71,72)]
VIEWS={i:v for v,(a,b) in enumerate(SCENES,1) for i in range(a,b+1)}
ENDS={b for a,b in SCENES}
# Key poses measured along the centre's route. The bend precedes the water.
MOVE={
 1:(0,.12,.28,.39),2:(0,.016,.04,.073),3:(.006,.033,.056),4:(.056,.074,.088,.101),
 5:(0,.026,.049),6:(.049,.07,.07),7:(.07,)*6,8:(.07,)*4,9:(.07,)*3,
 10:(.01,.05,.09,.127),11:(.001,.018,.041,.065,.094),12:(.214,.302,.351),
 13:(.351,.402,.45),14:(.45,)*4,15:(.08,.18,.337),
 16:(.002,.025,.124,.245),17:(.245,.34,.44),18:(.44,.477,.5,.52,.528),
 19:(.44,.477,.5,.52),20:(.44,.487,.52),
 21:(.58,.685,.775,.795),22:(.795,.826,.92,1),23:(.295,.416,.565,.678),24:(.678,.83,1)
}
TICKS={i:(54 if i in (2,3,4,43,44,47,48,65,66,68,69,70,71,72) else 38 if i in
       (8,9,10,14,15,23,26,27,28,29,30,31,32,33,34,36,37,38,39,46,49,50,51,52,56,59,61,62,63,64)
       else 26) for i in VIEWS}
SENTINEL=ORDER.index((0,2))


def flat(points):
    return [round(k,6) for p in points for k in p]


def camera(v,phase,z):
    # Aim at the ground and leave room for both information rails.
    if v in (5,6,7,8,14):
        return (0,0,65,0,61)
    if v==9:
        return (0,-2.5+phase*5,68,0,112)
    if v==4:
        return (0,z,62,0,126)
    if v==10:
        return (1.62,-4.84,67,0,207)
    if v==11:
        return (0,-5.04,65,0,121)
    if v in (12,13):
        return (1.62,z,61,0,176)
    if v==15:
        return (at(NARROW,0,2,z).x,z+.10,13+6*phase,73,502)
    if v==23:
        return (2.1,z+.36,49,15,197)
    if v==3:
        return (0,z,42+40*phase,0,123)
    if v==1:
        return (0,z+.68,48+12*phase,12-12*phase,113)
    if v==2:
        return (0,z+.28,35,-11,115)
    if v==24:
        return (0,z,63-20*phase,0,120)
    if v==17:
        return (0,z,56,0,138)
    if v in (16,21,22):
        return (0,z+.24,62,0,117)
    return (0,z,75,0,118)


def pose(i,t):
    v=VIEWS[i]
    if type(t) is not int or not 0<=t<=TICKS[i]:
        raise ValueError('Invalid pose')
    a,b=SCENES[v-1]
    j=i-a
    assert len(MOVE[v])==b-a+2
    p=t/TICKS[i]
    phase=(p+j)/(b-a+1)
    u=MOVE[v][j]+p*(MOVE[v][j+1]-MOVE[v][j])
    half={11:OPEN,19:WIDE,20:OPEN}.get(v,NARROW)
    poses=formation(half,u)
    z=poses[7].z
    cx,cz,pitch,yaw,scale=camera(v,phase,z)
    wet,detour=counts(half,u)
    assert not direct(half,(3.24,START),(3.24,END)) or v in (11,20)
    flock=[]
    for k,s in enumerate(poses):
        gait=(travel(half,s.col,s.z)/STRIDE+.23*k)%1
        flock.extend([round(x,6) for x in (s.x,s.z,s.yaw,s.slot,gait,int(s.wet),int(s.detour))])
    hero=poses[SENTINEL]
    # Independent projection witnesses. The trace uses real world positions.
    if v in (5,6,7,8,14):marks=[(0,.2,z),(0,.06,END),(3.24,.06,0)]
    elif v==9:marks=[(0,.04,cz),(-half,.04,cz),(half,.04,cz)]
    elif v in (4,10,12,13):marks=[(0,.03,z),(hero.slot,.03,z)]
    elif v==15:marks=[(hero.x,.51,z),(hero.x,.015,z)]
    elif v==23:marks=[(hero.x,.48,z),(hero.slot,.04,z)]
    else:marks=[(s.x,.32,s.z) for s in poses]
    return dict(id=i,tick=t,view=v,step=round(u*11200),progress=p,phase=phase,
        cx=cx,cz=cz,scale=scale,pitch=pitch,yaw=yaw,half=half,z=z,body=LENGTH,stride=STRIDE,
        flock=flock,marks=flat(marks),floor=flat(q for face in triangles(half) for q in face),
        wet=wet,detour=detour,
        bend=flat((p.x,p.z) for p in (at(half,0,2,k/10) for k in range(-48,49))) if v in (15,23) else [])


def project(s,point):
    x,y,z=point
    x-=s['cx']
    z-=s['cz']
    pitch,yaw=radians(s['pitch']),radians(s['yaw'])
    dx=x*cos(yaw)-z*sin(yaw)
    dy=y*cos(pitch)+(x*sin(yaw)+z*cos(yaw))*sin(pitch)
    return (540+dx*s['scale'],535-dy*s['scale'])


def testposes():
    for i,last in TICKS.items():
        for t in sorted({0,last//4,last//2,3*last//4,last}):
            yield pose(i,t)
