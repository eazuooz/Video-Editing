"""Two side views, one hinge. Cue progress and quasi-static samples are distinct."""
from math import sin,cos,radians,hypot
import pivot164 as model

BASE=(345,735)
MODEL=model.report()
VIEWS={i:i//3 for i in range(3,57)}
KEYS=tuple((i,60) for i in VIEWS)
# At cue boundaries. D7 resets the original fill. D17 swaps the locked
# fixture for a second unlocked fixture, aligning colours across two scales.
CLOCK=((0,30,84,84),(0,0,0,0),(0,0,36,60),(60,76,90,90),
       (90,90,90,90),(90,135,180,180),(0,38,90,90),(0,0,48,90),
       (0,0,0,0),(0,26,54,84),(0,10,18,26),(26,48,66,84),
       (84,84,84,84),(84,98,112,121),(121,144,144,144),
       (144,186,222,240),(0,20,58,84),(84,90,90,90))


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Expected lab cue and integer progress 0..60')
    v=VIEWS[i]
    a,b=CLOCK[v-1][i%3:i%3+2]
    clock=a+((b-a)*tick+30)//60
    display=('bowl' if 2<=v<=7 else 'link' if v in (8,9) else 'cart')
    displays=['bowl','cart'] if v>=17 else [display,display]
    trials=['hinged','hinged'] if v>=17 else ['rigid','hinged']
    slide=[0,0]
    if v==9:
        slide=[min(60,60*(i-k)+tick) if i>=k else 0 for k in (27,28)]
    return dict(id=i,view=v,tick=tick,clock=clock,slide=slide,displays=displays,trials=trials)


def camera(display,x):
    if display=='bowl':
        return 0.,-.085,1240.
    if display=='link':
        return 0.,0.,556.
    if display=='cart':
        return x,.37,284.
    raise ValueError(display)


def project(r,j,x,y):
    return 646+(x-r['cx'])*r['scale'],BASE[j]-(y-r['cy'])*r['scale']


def state(row,j):
    device,name=row['displays'][j],row['trials'][j]
    cart=device=='cart'
    p=model.frame('cart' if cart else 'bowl',name,row['clock'])
    x,y=p['pivot']
    cx,cy,s=camera(device,x)
    a,b=(p['rearDeg'],p['frontDeg']) if cart else (p['bowlDeg'],p['baseDeg'])
    # Two indexed seats on the blue and orange parts plus a shared spindle.
    # For the vessel they mark the two directions. The bolt seats become
    # visible when the coupler is shown on its own.
    d=.066 if device=='bowl' else .275
    points=[(x-d*cos(radians(a)),y-d*sin(radians(a))),(x,y),
            (x+d*cos(radians(b)),y+d*sin(radians(b)))]
    if cart:
        points+=p['wheels']
        # For raised tyres record the nearest point on the road below the gap.
        for k,(u,w) in enumerate(p['wheels']):
            floor=(u,0.) if u<0 and w<=hypot(u,w-model.RISE) else (max(0.,u),model.RISE)
            points.append(p['contacts'][k] or floor)
    elif device=='bowl':
        points+=p['vessel']+p['surface']+p['support']
    else:
        for side,k in ((-1,0),(1,1)):
            points.append((side*(d+.11*(1-row['slide'][k]/60)),0.))
    return dict(device=device,name=name,cx=cx,cy=cy,scale=s,blueDeg=a,orangeDeg=b,
                angle=b-a,remaining=p.get('remainingMl',0.),loss=p.get('spilledMl',0.),
                touching=p.get('touching',0),gap=p.get('gap',[0.]*3),
                x=[u for u,w in points],y=[w for u,w in points])


def focus(row,j):
    i=row['id']
    if i in (4,5,39,40,41):
        return 'middle'
    if 11<=i<=14 and j==0:
        return 'lip'
    if i in (15,16,17,26,30,31,32,46,54,55,56):
        return 'pivot'
    if i==29:
        return 'bolts'
    if 44<=i<=47:
        return 'rear'
    if i in (35,36):
        return 'front'
    return ''


def poses():
    rows=[]
    for i in VIEWS:
        prev=None
        for t in range(61):
            r=pose(i,t)
            # Full primary experiment histories, highlights and both sides
            # of the attachment, overflow and terrain transitions.
            step=1 if 9<=i<=20 or 33<=i<=50 else 6
            if (t in (0,30,60) or (i in (27,28) and t in (10,20,40,50,59)) or
                    (prev!=r['clock'] and r['clock']%step==0)):
                rows.append(r)
            prev=r['clock']
    return rows
