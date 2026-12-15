"""One star-shaped cake mesh. Cut in a horizontal plane, away from all vertices.
Coordinates on the table are counterclockwise. The third coordinate is height.
"""
from collections import Counter
from math import sqrt
from itertools import pairwise

# A deep notch reaches into the top tip. A tempting first ear is invalid.
STAR=((0,1),(-.30,.34),(-1,.34),(-.45,-.16),(-.65,-.85),(0,.53),
      (.65,-.85),(.45,-.16),(1,.34),(.30,.34))
EPS=1.e-9

def pairs(loop):
    return pairwise([*loop,loop[0]])

def orient(a,b,c):
    return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])

def area(points):
    return .5*sum(orient((0,0),a,b)for a,b in pairs(points))

def ears(points):
    """Simple counterclockwise loop with no holes. Reject both reflex and blocked corners."""
    if len(points)<3 or area(points)<=EPS:raise ValueError('need a positive loop')
    loop=list(range(len(points)))
    output=[];rejected=[]
    while len(loop)>3:
        for index,b in enumerate(loop):
            a,c=loop[index-1],loop[(index+1)%len(loop)]
            tri=(a,b,c)
            if orient(*(points[i] for i in tri))<=EPS:continue
            blockers=[i for i in loop if i not in tri and all(
                orient(points[j],points[k],points[i])>=-EPS for j,k in pairs(tri))]
            if blockers:
                rejected.append((tri,blockers))
                continue
            output.append(tri)
            loop.pop(index)
            break
        else:raise ValueError('no valid ear')
    if orient(*(points[i]for i in loop))<=EPS:raise ValueError('flat last triangle')
    return [*output,tuple(loop)],rejected

def interpolate(a,b,t):
    return tuple(x+(y-x)*t for x,y in zip(a,b,strict=True))

def corner(a,b,da,db):
    if da*db>=0:raise ValueError('no crossing inside the edge')
    t=da/(da-db)
    mixed=interpolate(a['normal'],b['normal'],t)
    length=sqrt(sum(x*x for x in mixed))
    if length<EPS:raise ValueError('ambiguous normal')
    return dict(t=t,normal=tuple(x/length for x in mixed),uv=interpolate(a['uv'],b['uv'],t),
                position=interpolate(a['position'],b['position'],t))

def whole():
    indices=list(range(len(STAR)))
    size=len(indices)
    p=[(*a,h)for h in (-.4,1.2)for a in STAR]
    cap,_=ears(STAR)
    tris=[(c,b,a)for a,b,c in cap]+[(a+size,b+size,c+size)for a,b,c in cap]
    for a,b in pairs(indices):tris.extend([(a,b,b+size),(b+size,a+size,a)])
    return p,tris

def slice_at(height=0.):
    """Geometric seam uses shared point indices. The cap may have its own UVs and normals."""
    p,old=whole()
    n=len(STAR)
    if not -.4<height<1.2:raise ValueError('height does not cross the solid')
    dist=[v[2]-height for v in p]
    crossed={};halves={-1:[],1:[]}
    def seam(i,j):
        a,b=sorted((i,j))
        if (a,b) not in crossed:
            crossed[a,b]=len(p)
            p.append(interpolate(p[a],p[b],dist[a]/(dist[a]-dist[b])))
        return crossed[a,b]
    for face in old:
        for sign,output in halves.items():
            loop=[]
            for a,b in pairs(face):
                if dist[a]*sign>0:loop.append(a)
                if dist[a]*dist[b]<0:loop.append(seam(a,b))
            output.extend((loop[0],loop[j],loop[j+1])for j in range(1,len(loop)-1))
    # The two triangles on every side add a point on its diagonal.
    # Triangulate the ten turns, then split the rim triangles at all ten
    # collinear points so no edge on the cap ends partway along a side.
    rim=[crossed[i,i+n] for i in range(n)]
    turns,rejected=ears([p[k]for k in rim])
    cap=[tuple(rim[i]for i in row)for row in turns]
    for i,j in pairs(list(range(n))):
        a,b=rim[i],rim[j]
        middle=crossed[i,j+n]
        face,=[tri for tri in cap if (a,b)in pairs(tri)]
        c,=[k for k in face if k not in (a,b)]
        cap.remove(face)
        cap.extend([(a,middle,c),(middle,b,c)])
    return dict(points=p,old=old,rim=rim,turns=turns,rejected=rejected,
        openSides=halves,cap=cap,lower=halves[-1]+cap,upper=halves[1]+[(c,b,a)for a,b,c in cap])

def volume(points,faces):
    return sum((points[a][2]+points[b][2]+points[c][2])*orient(points[a],points[b],points[c])/6
               for a,b,c in faces)

def exposed(faces):
    counts=Counter(edge for tri in faces for edge in pairs(tri))
    return [(a,b)for (a,b),n in counts.items()if n!=1 or counts[b,a]!=1]

def hull_indices(points):
    def chain(keys):
        out=[]
        for key in keys:
            while len(out)>1 and orient(points[out[-2]],points[out[-1]],points[key])<=EPS:out.pop()
            out.append(key)
        return out
    indices=sorted(range(len(points)),key=lambda i:points[i])
    return chain(indices)[:-1]+chain(indices[::-1])[:-1]

def circle_hits(xy,radius,polygon):
    """Distance from the ball centre to one convex polygon in the plane of a cap."""
    if all(orient(a,b,xy)>=0 for a,b in pairs(polygon)):return True
    for a,b in pairs(polygon):
        u,v=b[0]-a[0],b[1]-a[1]
        t=((xy[0]-a[0])*u+(xy[1]-a[1])*v)/(u*u+v*v)
        t=max(0.,min(1.,t))
        if (xy[0]-a[0]-t*u)**2+(xy[1]-a[1]-t*v)**2<=radius**2:return True
    return False

def hit(x,y,z,mode,radius=.086,gap=.6):
    """Union of convex prisms. Each has a horizontal face and two z limits."""
    if not 0<radius<gap/2:raise ValueError('choose a sphere that fits the gap')
    if mode not in ('original','hull','pieces'):raise ValueError('collider')
    spans=[(-.4,1.2)] if mode=='original' else [(-.4-gap/2,-gap/2),(gap/2,1.2+gap/2)]
    faces=[hull_indices(STAR)] if mode=='hull' else ears(STAR)[0]
    for lo,hi in spans:
        dz=max(lo-z,z-hi,0)
        if dz<=radius and any(circle_hits((x,y),sqrt(radius**2-dz**2),[STAR[i]for i in face])for face in faces):
            return True
    return False

def trials():
    # Frame 0 to 120. Hold at the last clear position and flag the first blocked sample.
    out={}
    for test,begin,end in [('between',(-1.48,.21,0),(1.48,.21,0)),('notch',(0,0,1.96),(0,0,-1.36))]:
        points=[interpolate(begin,end,j/120)for j in range(121)]
        out[test]={k:next((i for i,v in enumerate(points)if hit(*v,k)),None)
                    for k in ('original','hull','pieces')}
    return out

def summary():
    z=slice_at()
    return dict(section=len(z['rim']),turns=z['turns'],blocked=z['rejected'][0],
        capTriangleCount=len(z['cap']),sidesBefore=[len(exposed(m))for m in z['openSides'].values()],
        exposedAfter=[len(exposed(z[k]))for k in ('lower','upper')],
        volumes=[round(volume(z['points'],z[k]),6)for k in ('old','lower','upper')],
        hull=hull_indices(STAR),collision=trials())
