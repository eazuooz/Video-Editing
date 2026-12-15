"""Work samples for a bridge pennant, with an explicit demonstration clock."""
from math import sin,cos,pi,dist
from collections import defaultdict
from itertools import combinations

HEIGHT=.185
STEP_MS=1000/60
COSTS=(4,6,3,5)
BASE=10
STAGES=('pose','intersection','connectivity','output')
def pose(phase=0.,split_tail=True):
    """Two tails share the same upper band. Keep logical vertex IDs across adjacent faces."""
    vertices={}
    triangles=[]
    for r in range(6):
        for c in range(6):
            if split_tail and r>=2 and c in (2,3):
                continue
            corners=[]
            for u,v in [(c,r),(c,r+1),(c+1,r+1),(c+1,r)]:
                k=7*v+u
                x=(u-3)*.47
                y=1.62-v*.54
                if k not in vertices:
                    # Tie the top row to the support.
                    roll=phase+v*.69+.48*x
                    vertices[k]=(x+.14*v/6*sin(roll),y,.42*v/6*cos(roll))
                corners.append(k)
            a,b,c1,d=corners
            triangles.extend([(a,b,c1),(a,c1,d)])
    return vertices,triangles

def lerp(a,b,t):
    return tuple(x+t*(y-x)for x,y in zip(a,b,strict=True))

def area(face,v):
    a,b,c=[v[k] for k in face]
    u=[b[j]-a[j]for j in range(3)]
    w=[c[j]-a[j]for j in range(3)]
    return .5*sum((u[j]*w[(j+1)%3]-w[j]*u[(j+1)%3])**2 for j in range(3))**.5

def clip(mesh,height=HEIGHT):
    """Split the triangle edges once, retaining a separate topology for each half."""
    src,tri=mesh
    vertices=src.copy()
    crossings={}
    faces={1:[],-1:[]}
    def offset(a):
        delta=vertices[a][1]-height
        return 0. if abs(delta)<1e-9 else delta
    def point(a,b):
        key=tuple(sorted((a,b)))
        if key not in crossings:
            d,e=offset(a),offset(b)
            assert d*e<0
            k=max(vertices)+1
            crossings[key]=k
            vertices[k]=lerp(vertices[a],vertices[b],d/(d-e))
        return crossings[key]
    for f in tri:
        for side in (1,-1):
            ring=[]
            for a,b in zip(f,f[1:]+f[:1]):
                if side*offset(a)>=0:ring.append(a)
                if offset(a)*offset(b)<0:ring.append(point(a,b))
            for k in range(1,len(ring)-1):
                part=(ring[0],ring[k],ring[k+1])
                if area(part,vertices)>1e-12:faces[side].append(part)
    return vertices,faces,crossings

def by_edge(faces):
    parent=list(range(len(faces)))
    owner={}
    def root(j):
        while parent[j]!=j:
            parent[j]=parent[parent[j]]
            j=parent[j]
        return j
    for j,face in enumerate(faces):
        for e in combinations(face,2):
            prev=owner.setdefault(tuple(sorted(e)),j)
            parent[root(j)]=root(prev)
    blocks=defaultdict(list)
    for j,face in enumerate(faces):blocks[root(j)].append(face)
    return list(blocks.values())

def parts(phase=0.,split_tail=True,height=HEIGHT):
    vertices,halves,cross=clip(pose(phase,split_tail),height)
    result=[]
    for sign,tri in halves.items():
        for faces in by_edge(tri):
            ids=sorted(set(k for face in faces for k in face))
            lookup={v:i for i,v in enumerate(ids)}
            result.append(dict(side=sign,coords=[vertices[k]for k in ids],
                               indices=[tuple(lookup[k]for k in face)for face in faces]))
    return result

def clock(starts=(0,4,5,6),base=BASE,frames=12,duration=COSTS):
    """Illustrative millisecond costs, never timing data from a game or engine."""
    if len(duration)!=4 or min(duration)<=0 or len(starts)!=4 or min(starts)<0:
        raise ValueError('invalid stages')
    if tuple(starts)!=tuple(sorted(starts)) or max(starts)>=frames:
        raise ValueError('stage order or deadline')
    cpu=[base]*frames
    for j,millis in zip(starts,duration):cpu[j]+=millis
    return dict(cpu=cpu,peak=max(cpu),late=[i for i,v in enumerate(cpu) if v>STEP_MS],
                work=sum(duration),total=sum(cpu),slots=[i+1 for i in starts])

def summary():
    base,tri=pose()
    vertices,halves,crossings=clip((base,tri))
    grouped=parts()
    return dict(mesh=dict(vertices=len(base),triangles=len(tri),intersections=len(crossings),
                          current=dict(groups=len(grouped),triangles=[len(g['indices']) for g in grouped]),
                          unbrokenTail=len(parts(split_tail=False))),
                budgetMs=STEP_MS,heldFrames=12,exampleMs=BASE,stages=list(STAGES),extra=list(COSTS),
                single=clock((4,4,4,4)),spread=clock(),perFrame=clock((0,4,5,6),base=11),
                illustrative=True,measured=False)
