"""Episode 180. Analytic teaching bench in metres, linear RGB, +Y up.

The fixed orthographic camera looks along +Z at a unit sphere. Front coordinates
(x,y) are also the first two coordinates on the sphere. A distant white key
sweeps horizontally. The red card is a separate ideal-mirror experiment with
one bounce. All settings belong to this bench, not to a game.
"""
from math import cos, hypot, isfinite, pi, radians, sin, sqrt

HZ,END=60,120
CASES=('paint','phong','studio','plastic','metal','rough','frozen','trace','turn')
MIRROR=('frozen','trace','turn')
BASE=(.84,.47,.22)
RED=(.95,.035,.018)
SMOOTH,ROUGH=.36,.69
HALF=(1.4,1.1)
EYE_Z=-6.
INCOMING=(0.,0.,1.)
VIEW=(0.,0.,-1.)


def dot(a,b):
    return sum(x*y for x,y in zip(a,b,strict=True))


def unit(v):
    length=hypot(*v)
    if not length or not isfinite(length):
        raise ValueError('Expected a direction')
    return [c/length for c in v]


def reflect(incident,normal):
    # The ray points TO the surface. Light vectors in frame point FROM it.
    i,n=unit(incident),unit(normal)
    k=2*dot(i,n)
    return [a-k*b for a,b in zip(i,n)]


def surface(x,y):
    if not (isfinite(x) and isfinite(y)):
        raise ValueError('Nonfinite ray')
    r2=x*x+y*y
    return [x,y,-sqrt(1-r2)] if r2<=1 else None


def card(x,yaw):
    """Two-sided rectangle, yaw in degrees. Its bottom is above the sphere."""
    if not isfinite(x) or not isfinite(yaw) or abs(yaw)>40:
        raise ValueError('Invalid card')
    s,c=sin(radians(yaw)),cos(radians(yaw))
    return dict(center=[x,2.35,-2.],yaw=yaw,right=[c,0.,s],up=[0.,1.,0.],
                normal=[-s,0.,c],half=list(HALF))


def frame(case,tick):
    if case not in CASES or type(tick)!=int or not 0<=tick<=END:
        raise ValueError('Expected a bench case and integer tick 0..120')
    u=2*tick/END-1
    moving=case in ('frozen','trace')
    actual=card(2.8*u if moving else 0.,40*u if case=='turn' else 0.)
    angle=0. if case in MIRROR else 60*u
    a=radians(angle)
    pbr=case in ('plastic','metal','rough')
    metal=case in ('metal','rough')
    return dict(case=case,tick=tick,seconds=tick/HZ,angle=angle,
                light=[sin(a),0.,-cos(a)],metal=metal if pbr else None,
                roughness=(ROUGH if case=='rough' else SMOOTH) if pbr else None,
                card=actual if case in MIRROR else None,
                sampled=(card(-2.8,0.) if case=='frozen' else actual) if case in MIRROR else None)


def intersect(origin,direction,panel):
    """The finite edges count. A plane hit behind the ray never paints red."""
    d=unit(direction)
    delta=[c-p for c,p in zip(panel['center'],origin,strict=True)]
    denom=dot(d,panel['normal'])
    if abs(denom)<1e-10:
        return dict(hit=False,reason='parallel')
    t=dot(delta,panel['normal'])/denom
    if t<=1e-9:
        return dict(hit=False,reason='behind')
    point=[p+t*v for p,v in zip(origin,d)]
    offset=[t*v-b for v,b in zip(d,delta)]
    uv=[dot(offset,panel[k]) for k in ('right','up')]
    hit=all(abs(a)<=b+1e-10 for a,b in zip(uv,panel['half']))
    return dict(hit=hit,reason='card' if hit else 'outside',distance=t,point=point,uv=uv)


def image_point(target):
    """Project a point on the red card into the convex mirror, not its centroid.

    Rotational symmetry reduces the reflection path to one radial plane.
    Find where the outgoing direction and vector to the target are parallel.
    """
    x,y,z=target
    rho=hypot(x,y)
    if not (isfinite(rho) and isfinite(z) and z< -1):
        raise ValueError('Expected a point in front of the full sphere')
    if not rho:
        return [0.,0.]
    lo,hi=0.,sqrt(.5)
    for _ in range(48):
        r=(lo+hi)/2
        nz=-sqrt(1-r*r)
        rx,rz=-2*r*nz,2*r*r-1
        if rx*(z-nz)-rz*(rho-r)>0:
            lo=r
        else:
            hi=r
    k=(lo+hi)/2/rho
    return [k*x,k*y]


def direct(normal,light,metal,roughness):
    """Unit incident radiance. Lambert diffuse plus GGX with separable Smith
    masking and Schlick Fresnel, including N.L. No indirect light or tonemapping.
    """
    if type(metal)!=bool or not .1<=roughness<=1:
        raise ValueError('Invalid material')
    n,l=unit(normal),unit(light)
    nl,nv=dot(n,l),dot(n,VIEW)
    if min(nl,nv)<=0:
        return [0.]*3,[0.]*3
    h=unit([v+w for v,w in zip(l,VIEW)])
    nh=min(1.,max(0.,dot(n,h)))
    a2=roughness**4
    distribution=a2/(pi*(1+(a2-1)*nh*nh)**2)
    def smith(c):
        return 2*c/(c+sqrt(a2+(1-a2)*c*c))
    gain=distribution*smith(nl)*smith(nv)/(4*nv)
    f0=BASE if metal else (.04,)*3
    f=[c+(1-c)*(1-max(0.,min(1.,dot(VIEW,h))))**5 for c in f0]
    diffuse=[0.]*3 if metal else [c*(1-s)*nl/pi for c,s in zip(BASE,f)]
    return diffuse,[gain*s for s in f]


def probe(case,tick,x,y):
    """Sparse linear sample or None off the silhouette. The mirror isolates
    visibility from the direct-light BRDF. A frozen view reuses the first card.
    """
    f=frame(case,tick)
    n=surface(x,y)
    if n is None:
        return None
    r=reflect(INCOMING,n)
    diffuse,spec,env=[0.]*3,[0.]*3,[0.]*3
    hit=None
    if case in MIRROR:
        hit=intersect(n,r,f['sampled'])
        env=list(RED) if hit['hit'] else [.10,.16,.22]
    elif f['metal'] is not None:
        diffuse,spec=direct(n,f['light'],f['metal'],f['roughness'])
    else:
        nl=max(0.,dot(n,f['light']))
        diffuse=[c*(.14+.65*nl) for c in BASE]
        # Phong: comparing eye to reflected incident light is equivalent to
        # comparing the reflected eye ray to the direction of the light.
        if case!='paint' and nl>0:
            spec=[.8*max(0.,min(1.,dot(r,f['light'])))**32]*3
        if case=='studio' and r[1]>.52 and abs(r[0])<.38:
            env=[.24,.32,.38]
    rgb=[a+b+c for a,b,c in zip(diffuse,spec,env)]
    return dict(eye=[x,y,EYE_Z],point=n,normal=n.copy(),reflected=r,intersection=hit,
                diffuse=diffuse,specular=spec,environment=env,rgb=rgb)


def lobe(case):
    """Full horizontal width at half the axial red specular value, in metres.
    Use the same head-on light and measure before display compression.
    """
    if case not in ('phong','plastic','metal','rough'):
        raise ValueError('Expected a specular case')
    def value(x):
        return probe(case,END//2,x,0.)['specular'][0]
    peak=value(0.)
    a,b=0.,1.
    for _ in range(44):
        x=(a+b)/2
        if value(x)>peak/2:
            a=x
        else:
            b=x
    return dict(peakRed=round(peak,6),width=round(a+b,6))


def report():
    times=[0,END//2,END]
    def track(case):
        return [[round(v,6) for v in image_point(frame(case,t)['sampled']['center'])] for t in times]
    def hit(case,t):
        return probe(case,t,0.,.5)['intersection']
    red=[t for t in range(END+1) if hit('trace',t)['hit']]
    return dict(hz=HZ,end=END,ticks=times,radius=1.,angles=[frame('phong',t)['angle'] for t in times],
                phongX=[round(sin(radians(frame('phong',t)['angle']/2)),6) for t in times],
                roughness=[SMOOTH,ROUGH],lobes={c:lobe(c) for c in ('phong','plastic','metal','rough')},
                cardX=[frame('trace',t)['card']['center'][0] for t in times],
                tracedXY=track('trace'),frozenXY=track('frozen'),
                probeXY=[0.,.5],probeHit=[hit('trace',t)['hit'] for t in times],
                firstRed=red[0],lastRed=red[-1],redTicks=len(red),
                turnXY=[.3,.5],yaw=[frame('turn',t)['card']['yaw'] for t in times],
                turnHit=[probe('turn',t,.3,.5)['intersection']['hit'] for t in times],
                bounce=[round(c,6) for c in probe('trace',END//2,0.,.5)['reflected']],
                redAt=[round(c,6) for c in hit('trace',END//2)['point']])
