"""Episode 180. Same sphere and orthographic observer, two independent trials."""
from math import cos,radians,sin
import gloss180 as model

MODEL=model.report()
BASE=(345,735)
CX,RADIUS=460.5,150
VIEWS={i:i//3 for i in range(3,57)}
KEYS=tuple((i,t) for i in VIEWS for t in ((58,60) if i==51 else (2,60) if i==52 else (60,)))
CLOCK=((40,50,60,70),(60,60,60,60),(60,60,60,60),(10,25,40,60),
       (0,0,60,120),(0,0,18,36),(60,60,60,60),(60,60,60,60),
       (60,60,60,60),(60,60,60,60),(10,32,65,110),(110,100,90,80),
       (0,0,60,120),(0,30,60,120),(0,0,14,28),(0,14,28,28),
       (60,90,105,120),(110,90,75,60))
TRIALS=('plastic metal','paint phong','phong studio','phong phong','phong phong',
        'phong phong','metal rough','metal rough','plastic metal','plastic metal',
        'plastic metal','plastic metal','trace turn','frozen trace','frozen trace',
        'frozen trace','frozen trace','metal trace')
# Probes refer to actual pixel centres. The last one follows the object or light.
OFFSETS=((0,0),(0,75),(45,75),(-45,75),(-75,0),(75,0),(-15,0),(15,0),(0,-84),(60,0))


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Expected an experiment cue and integer progress 0..60')
    view=VIEWS[i]
    a,b=CLOCK[view-1][i%3:i%3+2]
    k=a+((b-a)*tick+30)//60
    return dict(id=i,view=view,tick=tick,clock=k,trials=TRIALS[view-1].split())


def state(row,j):
    v,k=row['view'],row['clock']
    name=row['trials'][j]
    t=({4:60,5:0,13:60}.get(v,k) if j==0 else k)
    if v==6:
        t=16
    if v in (15,16):
        t=60
    f=model.frame(name,t)
    mirror=name in model.MIRROR
    theta=radians(f['angle']/2)
    spot=[sin(theta),0.,-cos(theta)]
    sample=model.probe(name,t,.3 if v==13 else 0.,.5)
    hit=sample['intersection'] or {}
    # Only the translating panel emits a sight line. At a miss, extend
    # it to the same plane to reveal the finite edge of the real card.
    target=hit['point'] if mirror and (name!='turn' or hit['hit']) else [0.]*3
    spec=model.probe(name,t,0.,0.)['specular']
    width=MODEL['lobes'][name]['width'] if v==8 else 0.
    phase=0.
    if j==1:
        phase={6:k/18,15:k/28,16:1+k/28,17:2.,18:2.}.get(v,0.)
    return dict(name=name,t=t,angle=f['angle'],light=f['light'],spot=spot,
                metal=int(f['metal'] or False),rough=f['roughness'] or 0.,
                card=f['card']['center'] if mirror else [0.]*3,
                yaw=f['card']['yaw'] if mirror else 0.,
                sampled=f['sampled']['center'] if mirror else [0.]*3,
                image=model.image_point(f['sampled']['center']) if mirror else spot[:2],
                point=sample['point'],ray=sample['reflected'],hit=hit.get('hit',False),
                target=target,response=spec,width=width,phase=phase)


def positions(r):
    return [*OFFSETS,tuple(round(x*RADIUS) for x in r['image'])]


def display(rgb):
    # Common exposure and transfer. Measurements use linear pre-display values.
    return [round(255*(2*c/(1+2*c))**(1/2.2)) for c in rgb]


def sample(r,x,y):
    return model.probe(r['name'],r['t'],x/RADIUS,y/RADIUS)


def project(point,base):
    x,y,z=point
    return (808+45*(.93969262*x-.34202014*z),
            base+36-45*(.10260604*x+.9539392*y+.28190779*z))


def poses():
    # Sample long light sweeps every four model ticks. Keep all sight-line
    # construction ticks, translations and exact boundary transitions.
    rows=[]
    for i in VIEWS:
        last=None
        for t in range(61):
            r=pose(i,t)
            step=1 if r['view'] in (6,14,15,16,17) else 4
            if (r['clock']!=last and r['clock']%step==0) or t in (0,30,60) or (i,t) in KEYS:
                rows.append(r)
            last=r['clock']
    return rows
