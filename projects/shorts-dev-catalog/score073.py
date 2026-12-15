"""Geometry and discontinuous stage changes for the pennant demonstration."""
from functools import lru_cache
from math import sin,cos,pi
from itertools import combinations
import pennant073 as cloth

SCENES=[(3,6),(7,10),(13,15),(16,20),(21,24),(27,33),(34,38),(39,43),
        (46,48),(49,53),(54,57),(60,66),(67,71),(74,80),(81,84),(85,88)]
VIEWS={i:v for v,(a,b) in enumerate(SCENES,1)for i in range(a,b+1)}
ENDS={b for _,b in SCENES}
STILL={11,15,16,19,20,21,24,31,33,38,43,46,52,53,56,67,69,71,78,80,81,82,83,86}
TICKS={i:30 if i in STILL else 60 for i in VIEWS}
HEIGHT=cloth.HEIGHT
PHASE=-1.08

def ease(t):
    t=max(0,min(1,t))
    return t*t*(3-2*t)

def shifted(point,offset):
    return tuple(x+y for x,y in zip(point,offset,strict=True))

def skin(phase,weight):
    # One translation joint at every grid sample, with unit vertex weight.
    # No rotation or scale, so the deformed point is bind position + joint offset.
    verts,triangles=cloth.pose(phase)
    rest={k:(.47*(k%7-3),1.62-.54*(k//7),0.) for k in verts}
    moves={k:tuple((q-p)*weight for p,q in zip(rest[k],v))for k,v in verts.items()}
    return {k:shifted(rest[k],m)for k,m in moves.items()},triangles,rest,moves

@lru_cache(None)
def boundary():
    points,faces,edges=cloth.clip(cloth.pose(PHASE))
    return [points[k] for k in sorted(edges.values(),key=lambda j:points[j][0])]

@lru_cache(None)
def hull():
    from scipy.spatial import ConvexHull
    top=cloth.parts(PHASE)[0]['coords']
    solid=ConvexHull(top)
    return [tuple(map(int,t))for t in solid.simplices]

def pose(i,tick):
    last=TICKS[i]
    assert 0<=tick<=last
    view=VIEWS[i]
    u=tick/last
    t=ease(u)
    marks=[];lines=[];things=[];faces=[];stats=[]
    flags=0;step=0
    pitch=6.;yaw=0.;scale=202.;focus=-.14
    def prop(type,x,y,z,w,h,d,color,angle=0):
        things.extend((x,y,z,w,h,d,angle,color,type))
    def rod(a,b,color,r=.016):
        if sum((x-y)**2 for x,y in zip(a,b))>1e-9:
            lines.extend((*a,*b,color,r))
    def face(a,b,c,k):
        faces.extend((*a,*b,*c,k))
    def dot(p,color=7,r=.049):
        rod(shifted(p,(0,-r,0)),shifted(p,(0,r,0)),color,r)
    def mesh(points,indices,color,wire=False,front=.03):
        for a,b,c in indices:
            face(points[a],points[b],points[c],color)
        if wire:
            edges={tuple(sorted(pair))for f in indices for pair in combinations(f,2)}
            for a,b in sorted(edges):
                rod(shifted(points[a],(0,0,-front)),shifted(points[b],(0,0,-front)),5,.010)
    def seam(frac=1,depth=-.59):
        rod((-1.78,HEIGHT,depth),(-1.78+3.56*frac,HEIGHT,depth),7,.029)
    def bracket(x0,x1,y,z):
        rod((x0,y,z),(x1,y,z),7,.030)
        for x in (x0,x1):dot((x,y,z))
    def mount():
        prop(3,-1.78,-1.86,.27,.24,3.86,.28,8)
        rod((-1.88,1.66,0),(1.70,1.66,0),8,.055)
    def clothmesh(phase=PHASE,weight=1,wire=True,offset=(0,0,0)):
        v,f,_,_=skin(phase,weight)
        mesh({k:shifted(p,offset)for k,p in v.items()},f,0,wire)
    def pieces(offsets,colors=(1,2,6),wire=True):
        for frag,offset,color in zip(cloth.parts(PHASE),offsets,colors,strict=True):
            mesh([shifted(p,offset)for p in frag['coords']],frag['indices'],color,wire)
    zero=(0.,0.,0.)
    if view in (1,2,16):
        scale=149.;focus=-.58;pitch=8.
        prop(0,0,-2.99,.55,6.8,.71,1.75,0)
        mount()
        if view==2:
            scale=145.;pitch=3.
            prop(1,2.54,-2.39,1.77,2.19,3.35,1.09,8)
            theta=((i-7)+u)*pi*.79
            for arm in range(4):
                a=theta+arm*pi/2
                rod((2.48,.42,-.19),(2.48+.86*cos(a),.42+.86*sin(a),-.19),7,.059)
            step=round(12*t) if i==9 else 12 if i==10 else 0
            clothmesh()
            seam()
        else:
            fall=i in (6,88)
            phase=PHASE+((i-5)+u)*pi*1.33 if i<5 else PHASE
            if fall:
                # In world units, gravity advances with the square of physical example time.
                q=min(1,u*1.45)
                h=.5*9.81*(q*.38)**2
                pieces([zero,(-.48*q,-h,.12*q),(.44*q,-h,.08*q)])
            else:
                clothmesh(phase)
                if i==5:seam(ease(2*u))
                if view==16:seam(t if i==85 else 1.)
            step=0 if view==1 or i==85 else int((i-86+t)*6)
            if i==88:step=12
    elif view in (3,4,5,12,13):
        # The graph is made from 3D columns on a plank. The displayed costs are examples.
        pitch=8.;scale=151.;focus=0.
        prop(2,0,-1.85,.10,6.30,.24,1.10,8)
        if view==3:
            step=i-13
            for j in range(60):
                x=-3.01+.102*j
                h=.57 if j else .57+1.62*(t if i==14 else int(i>14))
                prop(4,x,-1.61,0,.080,h,.43,7 if j==0 else 1)
            stats=[1000/60,60]
        elif view==5:
            step=i-21
            pos=-1.61
            gap=(t if i==22 else int(i>22))
            for j,cost in enumerate(cloth.COSTS):
                x=(j-1.5)*1.49*gap
                y=pos*(1-gap)-1.61*gap
                prop(4,x,y,0,1.19,.164*cost,.65,(7,2,6,1)[j])
                pos+=.164*cost
            stats=list(cloth.COSTS)
        else:
            stages=list(zip((0,4,5,6),cloth.COSTS))
            base=10
            count=4
            if view==4:
                count=4 if i>=18 else 0
                stages=[(4,c) for c in cloth.COSTS]
                step=i-16
            elif view==12:
                count=[0,1,1,2,3,4,4][i-60]
                step=[0,0,4,4,5,6,11][i-60]
            else:
                step=i-67
                if i==67:stages=[(4,c) for c in cloth.COSTS]
                if i>=70:base=11
            costs=[base]*12
            for col in range(12):
                x=(col-5.5)*.485
                by=-1.61
                prop(4,x,by,0,.381,base*.102,.48,5)
                for j,(at,cost) in enumerate(stages[:count]):
                    if col==at:
                        prop(4,x,by+.102*costs[col],0,.381,.102*cost,.48,(7,2,6,1)[j])
                        costs[col]+=cost
                if view==12 and col==step:
                    dot((x,-1.335,-.32),7,.077)
            rod((-3.1,-1.61+cloth.STEP_MS*.102,-.37),(3.1,-1.61+cloth.STEP_MS*.102,-.37),3,.025)
            stats=costs+[base,max(costs)]
    elif view==6:
        weight=0 if i==27 else t if i==28 else 1
        phase=PHASE+pi*2*u if i in (29,30) else PHASE
        verts,tri,rest,moves=skin(phase,weight)
        # Rotate the viewing camera so that the depth of the wave is visible.
        yaw=-38
        for k,x in enumerate((-1.12,1.12)):
            o=(x,0,x*.76)
            mesh({a:shifted(p,o)for a,p in (verts if k else rest).items()},tri,0 if k else 4,True)
            if k and i in (29,30,31):
                for a,p in verts.items():
                    end=shifted(p,o)
                    dot(shifted(end,(.024,0,-.04)),7,.034)
                    if a%7 in (1,5) and a>=7:
                        rod(shifted(shifted(verts[a-7],o),(.024,0,-.04)),shifted(end,(.024,0,-.04)),7,.021)
        prop(3,0,-1.87,1.03,.15,3.87,.25,8)
        scale=174.
        if i==32:
            a=verts[42]
            rod(shifted(a,(1.12,0,.70)),shifted(rest[42],(1.12,0,.70)),3,.041)
        step=i-27
    elif view==7:
        mount()
        clothmesh()
        yaw=-53*(t if i==34 else 1.)
        pitch=19*(t if i==34 else 1.)
        scale=173.
        width=1.76
        left=-width
        right=left+2*width*(t if i==35 else int(i>35))
        distance=-1.78+3.11*(t if i==36 else int(i>36))
        if i>=35:
            rod((left,HEIGHT,-1.78),(right,HEIGHT,-1.78),7,.035)
        if i>=36:
            for x in (left,-.33,.33,right):
                rod((x,HEIGHT,-1.78),(x,HEIGHT,distance),7,.020)
            for j in range(1,11):
                z=-1.78+(distance+1.78)*j/10
                rod((left,HEIGHT,z),(right,HEIGHT,z),6,.014)
        step=i-34
    elif view==8:
        pitch=0.;scale=278.;focus=.08
        clothmesh()
        step=i-39
        # A crossing on a diagonal belongs to both incident triangles.
        pts=boundary()
        if i>=40:
            for j,p in enumerate(pts[:(2 if i==40 else 3 if i<43 else 10)]):
                dot(shifted(p,(0,0,-.06)),7 if j!=1 else 3,.057)
            if i>=41:
                for j in range(8 if i==43 else 2 if i==42 else 1):
                    a=j+int(j>=4)
                    rod(shifted(pts[a],(0,0,-.060)),shifted(pts[a+1],(0,0,-.060)),7,.031)
        if i==43:
            for x in (-1,1):
                rod((.54*x,HEIGHT,-.61),(1.54*x,HEIGHT,-.61),6,.017)
    elif view in (9,10,11):
        mount()
        q=(t if i in (48,57)else 0.)
        peel=ease((i-48+u)/2) if view==10 else 1
        colors=(1,2,6 if view==11 or i>=50 else 2)
        if i==46:clothmesh();seam()
        else:
            pieces([zero,(-.26*peel-.48*q,-.34-.22*q,0),(.26*peel-(.48*q if view==9 else 0),-.34-(.22*q if view==9 else 0),0)],colors)
        step=i-SCENES[view-1][0]
        if i in (47,48):
            bracket(-1.78-.48*q,1.98-.48*q,-2.17-.22*q,-.49)
        if i in (49,50,51,52):
            part=cloth.parts(PHASE)[1]
            for j,f in enumerate(part['indices'][:int(len(part['indices'])*(t if i==49 else 1))]):
                points=[shifted(part['coords'][n],(-.26*peel,-.34,-.045))for n in f]
                face(*points,7)
        if i in (54,55,56):
            part=cloth.parts(PHASE)[1]
            indices=part['indices'][0]
            for n in indices:
                p=shifted(part['coords'][n],(-.26,-.34,-.06))
                dot(p,7,.058)
                marks.extend(p)
            stats=list(indices)
        focus=-.31;scale=192.
    elif view in (14,15):
        step=i-SCENES[view-1][0]
        # Compare the SAME joined upper fragment with a rigid copy. The slot between
        # its legs is bridged by the convex hull, unlike the surface itself.
        pitch=8.
        scale=148.
        focus=.27
        prop(3,0,-1.96,.2,.17,3.42,.28,8)
        dy=-.94*min(1,u*1.24)**2 if i in (74,75,76,84) else -.7
        for j,x in enumerate((-1.69,1.69)):
            phase=PHASE+(2*pi*u if not j and i in (74,75,76,84) else 0)
            piece=cloth.parts(phase)[0]
            coords=[shifted(p,(x,dy,0))for p in piece['coords']]
            mesh(coords,piece['indices'],0 if not j else 1,True)
            if j and i>=77:
                tris=hull()
                if i==77:tris=tris[:int(t*len(tris))]
                for a,b in sorted({tuple(sorted(e))for tri in tris for e in combinations(tri,2)}):
                    rod(shifted(coords[a],(0,0,-.022)),shifted(coords[b],(0,0,-.022)),7,.012)
            if i>=79:
                # Mark the gap on each side at its measured extreme y.
                lo,hi=sorted([p for p in coords if abs(p[1]-dy-HEIGHT)<1.e-7],key=lambda p:p[0])[4:6]
                if j:rod(shifted(lo,(0,0,-.12)),shifted(hi,(0,0,-.12)),3,.042)
                for a in (lo,hi):
                    dot(shifted(a,(0,0,-.1)),7,.059)
                marks.extend((*lo,*hi))
        stats=[len(hull())]
    else:raise ValueError(view)
    return dict(id=i,view=view,tick=tick,progress=t,step=step,flags=flags,
                focus=focus,pitch=pitch,yaw=yaw,scale=scale,faces=faces,things=things,
                lines=lines,marks=marks,stats=stats)

def testposes():
    for i,last in TICKS.items():
        out=set(range(0,last+1,10))|{last//2}
        if i in (4,5,6,8,9,14,22,28,29,32,34,36,40,48,49,54,57,66,74,77,79,84,85,88):
            out.update(range(0,last+1,5))
        for tick in sorted(out):
            yield pose(i,tick)
