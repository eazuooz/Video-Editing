"""Greenhouse in metre-wide cells. Positions are centres. The two cameras share one clock."""
from math import sin, cos, radians
from mist089 import Room, spreading, mask, transmittance

SCENES=[[2,2],[3,4],[5,5],[6,7],[8,9],[10,10],[11,12],[13,13],[14,14],[16,17],[18,19],[20,21],[22,23],[24,25],[26,26],[27,27],[28,29],[30,31],[32,32],[34,35],[36,37],[38,39],[40,40],[41,41],[42,43],[44,45],[46,47],[48,49],[50,50],[51,52],[53,54],[55,56],[58,59],[60,61],[62,62],[63,63],[64,64],[66,66],[67,67],[68,68],[69,69],[70,70],[71,72],[74,74],[75,76],[77,77],[78,78],[79,79],[80,80],[81,81]]
VIEWS={i:j for j,(a,b) in enumerate(SCENES,1) for i in range(a,b+1)}
TICKS={i:(48 if v in (1,7,9,14,24,25,31,33,34,35,39,45,47,48) else 32) for i,v in VIEWS.items()}
START=(-2,1,-2)
BLUE=(1,1,-2)
GOLD=(1,1,2)
PATH=[(-2,1,z) for z in range(-2,3)]+[(x,1,2) for x in range(-1,2)]+[(1,1,z) for z in (1,0,-1,-2)]
SPREAD=spreading(Room(opened=True))
CLOSED=spreading(Room())
BUDGET={j:[c for c,k in spreading(Room(j),(0,1,0))[:240]] for j in ('hall','aisle')}
CLOUD=[(x,y,z) for x in range(-4,5) for y in range(5) for z in range(-3,2)
       if (x/4.4)**2+((y-2)/2.45)**2+((z+1)/2.5)**2<=1.]
CLEAR=[(x,y,z) for x in range(-4,5) for y in range(5) for z in (-2,-1,0)]


def project(cam,pos,panel):
    pitch,yaw,span,*focus=cam
    a,b=radians(pitch),radians(yaw)
    x,y,z=(v-f for v,f in zip(pos,focus,strict=True))
    h=cos(b)*x-sin(b)*z
    v=cos(a)*y+sin(a)*(sin(b)*x+cos(b)*z)
    return 540+h*1080/span,270+540*panel-v*1080/span


def encode(p,rho=255):
    x,y,z=p
    if not (-12<=x<=12 and 0<=y<=4 and -6<=z<=6 and 1<=rho<=255):
        raise ValueError(p)
    return ((x+12)+25*(y+5*(z+6)))*256+rho


def decode(code):
    i,rho=divmod(code,256)
    return (i%25-12,(i//25)%5,i//125-6),rho


def rgb_cells(points,rho=255):
    return [encode(p,rho) for p in points]


def ramp(t,a=0.,b=1.):
    v=max(0.,min(1.,(t-a)/(b-a)))
    return v*v*(3-2*v)


def window(v,t):
    if v<=3 or v in (6,7,26,27) or 28<=v<=37 or v==50:
        return 'room'
    if 12<=v<=19:
        return 'beam'
    if 38<=v<=43:
        return 'width'
    if 44<=v<=48:
        return 'vent'
    return 'flower'


def route(v,t):
    a,b={
      1:(0,0),2:(0,0),3:(0,0),6:(0,16),7:(7,17),26:(0,0),27:(0,0),
      28:(0,2),29:(2,3),30:(3,4),31:(0,5),32:(2,6),
      33:(0,12),34:(0,14),35:(14,20),36:(20,22),37:(11,16),50:(12,18)
    }[v]
    return round(a+(b-a)*ramp(t,.04,.84))


def ray(v,t):
    # Empty, then one and two unit-thick slabs. Moving sample points cover a separate profile.
    u=ramp(t,0,.82)
    if v==16: length=0
    elif v==17:length=u
    elif v==18:length=1+u
    elif v==19:length=2
    elif v<14:length=0
    else:length=2*u
    z=-2+4*ramp(t) if v<16 else length-.5
    return length,z


def cells(v,t):
    style=window(v,t)
    if style=='room':
        frontier=route(v,t)
        air=CLOSED if v==6 else SPREAD
        return rgb_cells(p for p,c in air if c<=frontier)
    if style=='width':
        raise ValueError('Specify a width first')
    if style=='beam':
        length,_=ray(v,t)
        return [encode((x,y,z),round(r*255))
           for z in (0,1) if (r:=min(1,max(0,length-z)))>=.002
           for x in range(-2,3) for y in range(4)]
    if v in (8,9,44,45,46,47,48):
        radius={8:1.8*ramp(t),9:1.8,44:0,45:1.52*ramp(t,.06,.75),46:0,
                47:2.39*ramp(t,.06,.85),48:2.39}[v]
        hole=mask(CLEAR,(0,2,-1),radius,v==45) if radius>0 else set()
        refill=round(255*ramp(t,.05,.94)) if v==48 else 0
        return [encode(pt,255 if pt not in hole else refill) for pt in CLEAR if pt not in hole or refill]
    if v==4:return rgb_cells(CLOUD[:round(ramp(t)*len(CLOUD))])
    if v==5:return [encode((0,2,0),round(20+235*ramp(t)))]
    if v==49:return rgb_cells(c for c in CLEAR if c[0]>=0 or c[2]==0)
    return rgb_cells(CLOUD)

def pose(i,tick):
    v=VIEWS[i]
    if type(tick) is not int or not 0<=tick<=TICKS[i]:
        raise ValueError('Invalid tick')
    a,b=SCENES[v-1]
    elapsed=tick/TICKS[i]
    t=(i-a+elapsed)/(b-a+1)
    kind=window(v,t)
    top=[9,-5+10*t,12,0,1.9,.3]
    bottom=[38,16-22*t,17.6,0,1.95,0]
    size=0
    ground=route(v,t) if kind=='room' else 0
    length,z=ray(v,t) if kind=='beam' else (0.,0.)
    brightness=100*transmittance([length],1)
    if kind=='width':
        top=[64,0,30,0,1,0]
        bottom=[63,0,30,0,1,0]
        size=round(240*(ramp(t,.02,.92) if v==39 else .05 if v==38 else 1))
        field,other=[rgb_cells(BUDGET[k][:size]) for k in ('hall','aisle')]
    else:
        field=cells(v,t)
        other=field
    if kind=='room':
        top=[34,-49+14*t,16,0,1.3,0]
        bottom=[90,0,15,0,1,0]
        if v in (37,50):
            top=[0,-90,10,1,1.55,0]
        if v in (28,29,30,31,32):
            top=[31,25-18*t,10,-1.8,1,-2]
            bottom=[90,0,11,-1.65,1,-2]
    elif kind=='beam':
        top=[0,0,10,0,1.65,0]
        bottom=[0,-90,11,0,1.6,0]
    elif kind=='vent' or v in (8,9,49):
        top=[0,0,12,.3-.6*t,2,0]
        bottom=[12,-15+9*t,15.5,0,2,-1]
    elif v in (20,21,22,23,24,25):
        top=[4,-6+t*12,12.8,0,2,0]
        bottom=[25,-28+14*t,17.,0,2,0] if v!=21 and v!=22 else [22.,-22,6,0,1.6,0]
    elif v==5:
        bottom=[26,-18+t*15,4.,0,2,0]
    noise=(ramp(t) if v==24 else 1 if v==25 else 0)
    return dict(id=i,tick=tick,step=round(t*120),view=v,kind=kind,progress=elapsed,t=t,
                above=top,below=bottom,amount=size,field=field,other=other,cost=ground,
                thickness=length,head=z,light=brightness,smooth=v in (9,10,11,22,23,24,25,45,47,48),
                noise=noise,phase=(t*3 if v==25 else 0),
                hall=max((abs(decode(c)[0][0]) for c in field),default=0),
                aisle=max((abs(decode(c)[0][0]) for c in other),default=0))


def testposes():
    for i,last in TICKS.items():
        for t in sorted({0,last//4,last//2,3*last//4,last}):
            yield pose(i,t)

def markers(s,k):
    v=s['view']
    if s['kind']=='room':
        if 28<=v<=32:
            return (START,(-3,1,-2),(-2,2,-2) if v==29 and k==0 else (-2,1,-1))
        return (START if k==1 or v not in (37,50) else (1,1.2,0),BLUE,GOLD)
    if s['kind']=='width':
        far=s['aisle'] if k else s['hall']
        return ((0,3.9,0),(max(1,far),3.9,0),(-max(1,far),1,0))
    if s['kind']=='beam':
        return ((-2.6,1,2),(0,1.5,2.4),(2.6,1,2)) if k==0 else ((0,1.5,-4),(0,1.5,2.4),(.58,1.5,s['head']))
    if k==0:
        return ((0,2,2.5),(-1.9,1.5,2.5),(1.9,1.5,2.5))
    if v==5:
        return ((0,2,0),(-.5,2,0),(.5,2,0))
    if v in (21,22):
        return ((0,1.55,0),(-.8,1.55,0),(.8,1.55,0))
    return ((0,2,-1),(-2,2,-2),(2,2,-2))
