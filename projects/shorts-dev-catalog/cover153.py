"""Dry paint test on a stationary robot, in metres. An illustrative model only.

The robot faces +Z. A spherical paint pellet travels from behind along +Z.
The sign's decorative trim is visible but outside its optional collision box.
A closed tangency counts. Freeze the pellet at first contact, with no response
forces, splatter physics, damage rules or assumptions about any game.
"""
from math import ceil, isfinite, sqrt

HZ=60
END=48
START_Z=-1.45
SPEED=3.
RADIUS=.05
# Bounds along X, Y, Z. The body box is the torso in this demonstration.
BODY=((-0.50,0.50),(.50,1.70),(0.,.56))
SIGN=((-0.30,0.30),(.80,1.40),(-.40,-.34))
MESH=((-0.33,0.33),(.77,1.43),(-.40,-.34))


def _event(name,bounds,x,y):
    # A straight sweep, not a ray through the centre or a square dilation.
    # The nearest point on the leading face may be on an edge or a corner.
    px=min(bounds[0][1],max(bounds[0][0],x))
    py=min(bounds[1][1],max(bounds[1][0],y))
    pz=bounds[2][0]
    reach2=RADIUS**2-(x-px)**2-(y-py)**2
    if reach2 < -1e-14:
        return None
    if abs(reach2)<=1e-14:
        reach2=0.
    z=pz-sqrt(reach2)
    t=round((z-START_Z)*HZ/SPEED,9)
    if not 0<=t<=END:
        return None
    return dict(target=name,timeTicks=t,firstTick=ceil(t),centerZ=round(z,9),point=[px,py,pz])


def cast(*,x=0.,y=1.10,attached=True,collides=True):
    """First stop on the finite route, or None. Only enabled, present shapes compete."""
    if any(type(q) not in (float,int) or not isfinite(q) for q in (x,y)):
        raise ValueError('Finite lane coordinates required')
    if type(attached)!=bool or type(collides)!=bool:
        raise ValueError('Use boolean sign switches')
    candidates=[_event('body',BODY,x,y)]
    if attached and collides:
        candidates.append(_event('sign',SIGN,x,y))
    return min((v for v in candidates if v),key=lambda v:v['timeTicks'],default=None)


def project(point,view):
    """Orthographic right, up and increasing depth in metres, before screen scaling."""
    x,y,z=point
    if view=='rear':
        return [x,y,z]
    if view=='side':
        return [z,y,-x]
    raise ValueError('Choose rear or side')


def _blocker(ball,view,attached):
    # One sight line to the front of the ball, not a claim about its whole outline.
    u,v,depth=project(ball,view)
    blocked=[]
    for name,box in [('body',BODY),('sign',MESH)]:
        if name=='sign' and not attached:
            continue
        a,b,c=box
        across,near=(a,c[0]) if view=='rear' else (c,-a[1])
        if across[0]<=u<=across[1] and b[0]<=v<=b[1] and near<depth-RADIUS-1e-9:
            blocked.append((near,name))
    return min(blocked)[1] if blocked else None


def frame(tick,*,x=0.,y=1.10,attached=True,collides=True,view='rear'):
    """A seekable 60 Hz state. 'paint' marks only the first surface hit, from that tick on."""
    if type(tick)!=int or not 0<=tick<=END:
        raise ValueError('Tick outside flight')
    event=cast(x=x,y=y,attached=attached,collides=collides)
    hit=event if event and tick>=event['firstTick'] else None
    ball=[x,y,hit['centerZ'] if hit else round(START_Z+SPEED*tick/HZ,9)]
    return dict(tick=tick,attached=attached,signActive=attached and collides,ball=ball,
                paint=hit,justHit=bool(hit and hit['firstTick']==tick),view=view,
                projected=project(ball,view),centerBlockedBy=_blocker(ball,view,attached))


def report():
    return dict(hz=HZ,lastTick=END,radius=RADIUS,speed=SPEED,startZ=START_Z,
                boxes={name:[list(a) for a in box] for name,box in
                       [('body',BODY),('signMesh',MESH),('signCollider',SIGN)]},
                noSign=cast(attached=False),decoration=cast(collides=False),active=cast(),
                lanes=[dict(x=x,stop=cast(x=x)) for x in (.33,.35,.36,.56)],
                sightLineAt24={v:frame(24,collides=False,view=v)['centerBlockedBy']
                               for v in ('rear','side')})
