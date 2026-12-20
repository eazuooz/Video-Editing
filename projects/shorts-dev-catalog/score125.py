"""Cue clock and independent gait125 expectations. The editor receives only cues."""
from math import dist, floor, hypot
import gait125 as model

CUES=((4,7),(8,9),(10,12),(13,16),(17,20),(21,24),(25,28),(29,32),(35,37),
      (38,40),(41,43),(44,46),(47,49),(50,52),(53,55),(56,59),(60,62))
VIEWS={i:v for v,(a,b) in enumerate(CUES,1) for i in range(a,b+1)}
RANGES={4:(0,12),5:(12,24),6:(24,40),7:(40,64),11:(0,24),12:(24,24),
        15:(0,24),16:(24,24),18:(0,8),19:(8,12),20:(12,22),21:(22,23),
        22:(23,24),23:(24,24),24:(24,24),25:(24,24),26:(24,32),27:(32,40),28:(40,40),
        29:(0,20),30:(20,24),31:(24,40),32:(40,64),35:(24,30),36:(30,36),37:(36,40),
        50:(24,24),51:(24,36),52:(36,36),53:(24,28),54:(28,36),55:(36,40),
        60:(22,24),61:(24,40),62:(40,136)}
EXTRA={11:(15,45),15:(15,45),22:(29,),26:(15,45),27:(15,45),31:(4,15,45,56),
       32:(18,20,23,40,58),51:(20,40),54:(15,37,45),59:(15,42,44,45,46,50),
       62:(5,10,15,20,25,35,40,45,50,55)}
KEYS=((5,0),(7,30),(9,30),(11,60),(15,60),(20,60),(22,0),(22,60),
      (26,60),(27,60),(31,30),(32,0),(32,20),(32,40),(35,60),(37,60),
      (40,30),(43,30),(46,30),(48,30),(49,30),(51,30),(52,30),(53,60),
      (54,30),(54,45),(55,60),(58,30),(59,60),(61,30),(62,10),(62,60))
ORDER=('LF','RM','LR','RF','LM','RR')
ORIGIN=[48,0,46]
EDGE=[66,8,46]


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Expected a robot cue and an integer cue tick in 0..60')
    a,b=RANGES.get(i,(0,0))
    v=VIEWS[i]
    return dict(id=i,view=v,tick=tick,clock=floor(a+(b-a)*tick/60+.5),
                shift=16*tick/60 if i==59 else 0.,low=i==48,raised=v in (14,15,17))


def pilot():
    for i in VIEWS:
        ticks={30,*EXTRA.get(i,())}
        if i in RANGES or i==59:
            ticks.update((0,60))
        for t in sorted(ticks):
            yield pose(i,t)


def opposite(leg):
    # Reflect the chosen knee through the hip-to-foot line.
    p,k,f=(leg[n] for n in ('hip','knee','foot'))
    axis=[b-a for a,b in zip(p,f)]
    t=sum((b-a)*d for a,b,d in zip(p,k,axis))/dist(p,f)**2
    return [2*(a+t*d)-b for a,b,d in zip(p,k,axis)]


def expected(r):
    if r!=pose(r['id'],r['tick']):
        raise ValueError('Changed experiment or timing')
    v,t=r['view'],r['clock']
    full=model.state(t,raised=r['raised'])
    body=full['body']
    body[2]+=r['shift']
    legs=[]
    for name in ORDER:
        source=full['legs'][name]
        hip,goal,phase=source['hip'],source['target'],source['phase']
        if v==3:
            rest=model.state(0)['legs'][name]
            goal=[rest['foot'][0]+body[0],0,rest['foot'][2]]
            phase='carry'
        if v==14 and name=='LF':
            u=(t-24)/16
            goal=[48+24*u,8*u,46]
            phase='direct'
        if v==16:
            hip=[hip[0],hip[1],hip[2]+r['shift']]
            if name=='LF':
                goal=model.report()['limit']['target']
                phase='reach'
        sol=model.solve(hip,goal)
        knee=opposite(sol) if r['low'] and name=='LF' else sol['knee']
        foot=sol['foot']
        gap=foot[1]-model.ground(foot[0],r['raised'])
        legs.append(dict(name=name,phase=phase,hip=hip,knee=knee,foot=foot,target=goal,
                         angle=sol['kneeDegrees'],requested=sol['requested'],miss=sol['miss'],
                         upper=dist(hip,knee),lower=dist(knee,foot),gap=gap,
                         contact=sol['reachable'] and abs(gap)<1e-5))
    lf=legs[0]
    hx=lf['hip'][0]
    ring=[hx,model.ground(hx,r['raised']),46]
    return dict(body=body,legs=legs,ring=ring,goal=full['legs']['LF']['goal'],other=opposite(lf),
                contacts=sum(p['contact'] for p in legs),lag=hx-lf['foot'][0],
                slip=lf['foot'][0]-48,edgeHeight=6 if v==14 else 20 if v==15 else 0)


def kind(row,j):
    v=row['view']
    return ('robot' if j==0 else 'plan' if v in (1,8,17) else 'toe' if v<=7
            else 'edge' if v in (14,15) else 'triangle')


def unit(v):
    return [x/hypot(*v) for x in v]


def cross(a,b):
    x,y,z=a
    l,m,n=b
    return [y*n-z*m,z*l-x*n,x*m-y*l]


def projection(row,q,j):
    """Continuous panel-local pixel coordinates, top down. Each panel is 1080 x 540."""
    view=kind(row,j)
    lf=q['legs'][0]
    p,k,f=lf['hip'],lf['knee'],lf['foot']
    b=q['body']
    x,y=[1,0,0],[0,1,0]
    if view=='robot':
        forward=unit([-.35,-.65,-1])
        x=unit(cross(forward,y))
        y=cross(x,forward)
        center,width=[b[0]+5,21,15 if row['view']==16 else 0],304 if row['view']==16 else 264
    elif view=='plan':
        center,width=[b[0]+5,0,0],260
        y=[0,0,-1]
    elif view=='toe':
        center,width=[60,8,46],78
        y=unit([0,1,-.32])
    elif view=='edge':
        center,width=[60,10,46],66
    else:
        x=unit([f[0]-p[0],0,f[2]-p[2]])
        center,width=([(p[0]+f[0])/2,25,(p[2]+f[2])/2],146) if row['view']==9 else (
            ([48,20,51],144) if row['view']==16 else ([48,20,31],130))
    marks=[p,k,f,lf['target'],ORIGIN,q['ring'],q['goal'],q['other'],EDGE,
           [66,q['edgeHeight'],46],[48,20,46],[72,20,46],[72,8,46]]
    def dot(a,v):
        return sum((m-n)*d for m,n,d in zip(a,center,v))*1080/width
    return [n for a in marks+[l['foot'] for l in q['legs']] for n in (540+dot(a,x),270-dot(a,y))]
