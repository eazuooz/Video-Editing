"""An independently authored gait and a search across 72 possible start poses."""
from math import cos,sin,radians,pi,dist
from match091 import (Frame, sample, INDEX, intent, rank, choose, features, smooth,
                      transition, align, mix, SPEED, ANKLE, HALF_WIDTH)

SCENES=[[2,2],[3,3],[4,5],[6,6],[7,8],[9,10],[11,11],[12,12],[13,13],[14,14],[15,15],[17,18],[19,20],[22,22],[23,23],[24,25],[26,26],[27,27],[28,29],[30,31],[32,33],[34,35],[36,37],[38,38],[39,40],[41,41],[43,43],[44,45],[46,47],[48,49],[50,51],[52,52],[53,54],[55,56],[57,57],[58,59],[60,61],[62,63],[65,66],[67,67],[68,69],[70,70],[71,71],[72,72],[73,74],[75,75],[76,77],[78,78],[79,80],[81,82],[84,85],[86,87]]
VIEWS={i:v for v,(a,b) in enumerate(SCENES,1) for i in range(a,b+1)}
TICKS={i:(60 if v in (2,6,10,12,16,17,18,23,36,37,38,39,40,41,44,47,50,51,52)
          else 44 if v in (1,3,7,8,9,11,13,14,19,22,27,30,45,46,48) else 32)
       for i,v in VIEWS.items()}
QUERY=features('A',0)+intent(90)
RANK=rank(QUERY[:12],QUERY[12:],INDEX)
COST={key:cost for key,_,_,cost in RANK}
BEST=RANK[0][0]


def ramp(t,start=0.,stop=1.):
    x=max(0.,min(1.,(t-start)/(stop-start)))
    return x*x*(3.-2.*x)


def project(cam,pos,panel):
    pitch,yaw,span,*focus=cam
    a,b=radians(pitch),radians(yaw)
    x,y,z=(v-f for v,f in zip(pos,focus,strict=True))
    h=cos(b)*x-sin(b)*z
    v=cos(a)*y+sin(a)*(sin(b)*x+cos(b)*z)
    return 540+h*1080/span,270+540*panel-v*1080/span


def stroll(tick):
    # Static stance, then a short first swing, one full cycle and a closing step.
    if tick<0:
        p=sample("A",-12)
        return Frame((0.,.812-.035*smooth((tick+6)/6),-.03,0.),p.left,(HALF_WIDTH,ANKLE,-.06,0.),-pi/2)
    if tick<24:
        p=sample("A",tick-12)
        u=smooth(tick/24)
        y=p.right[1]
        return Frame((0.,p.root[1],-.03+.21*u,0.),p.left,
                     (HALF_WIDTH,y,-.06+.42*u,0.),p.phase)
    if tick<=72:
        return sample("A",tick-12)
    p=sample("A",60)
    u=smooth((tick-72)/24)
    y=ANKLE+.105*sin(pi*u)**2
    return Frame((0.,.777+.035*u,.9+.15*u,0.),(-HALF_WIDTH,y,.72+.30*u,0.),
                 p.right,p.phase+pi*u)


def movement(v,i,t,u):
    if v in (1,2,3,4,51,52):
        if v==1:k=round(-35+34*t)
        elif v in (2,51,52):k=round(-12+24*t)
        else:k=-1 if i==4 or (v==4 and t<.5) else 0
        choice=BEST if v==52 else ('B',0)
        return transition(choice[0],k,12 if v==52 else 0,choice[1]),k,choice
    if 5<=v<=11:
        left,right={5:(-6,-1),6:(0,72),7:(72,96),8:(-4,96),9:(-4,96),
                    10:(-4,56),11:(56,96)}[v]
        k=round(left+(right-left)*u)
        return stroll(k),k,('A',0)
    if v in (12,13,14,15):
        k=round(48*u) if v==12 else round(24*u) if v==13 else 0
        return sample('A',k),k,('A',0)
    if v in (16,17,18,19,20,21,22,23,24,25,26):
        k=round(60*u) if v in (16,17,18,23) else round(23*u)*2 if v in (19,20) else 0
        name='A' if v==17 else ('B' if u<.5 else 'C') if v==18 else 'C'
        if v==18:k=round(60*(2*u if u<.5 else 2*u-1))
        return sample(name,k),k,(name,0)
    if 27<=v<=35:
        return sample('A',0),0,('A',0)
    if v in (36,37,38,39,40,41,42):
        name={36:'A',37:'B',38:'C'}.get(v,'B')
        k=round(48*u) if v<=38 else round(24*u) if v<42 else 24
        if v<=38:return sample(name,k),k,(name,0)
        return align(name,k,0),k,(name,k)
    if v==43:
        p=align(*BEST,0)
        return p,0,BEST
    if v in (44,45,46,47):
        k=round(55*u) if v==44 else round(-6+12*t) if v==45 else round(-12+30*u)
        return transition('B',k,12 if v==47 else 0,BEST[1]),k,BEST
    playing=('C',0)
    choice=choose(COST,playing) if v==50 else playing
    k=round(48*u) if v!=49 else 0
    return align(*choice,k),k,choice

def pose(i,tick):
    v=VIEWS[i]
    first,last=SCENES[v-1]
    t=tick/TICKS[i]
    u=(i-first+t)/(last+1-first)
    body,k,(clip,start)=movement(v,i,t,u)
    x,y,z,yaw=body.root
    angle=-48
    if v==14:angle=-48+48*smooth(t)
    close=v in (2,3,4,12,13,21,22,28,37,41,45,46,47,51,52)
    high=18 if v!=14 else 18+64*smooth(t)
    if close:
        # Show the feet from behind. The elevated rear view keeps left on the left.
        above=[19,-17,2.28,x,.32,z+.065]
    else:
        above=[high,angle,5.1,x,.842,z]
    overhead=v not in (1,2,3,4,5,6,7,10,11,12,13,21,22,28,45,46,47,51,52)
    if overhead:
        below=[89,0,3.72,.16,0.,.24]
        if v in (8,9):below=[89,0,4.34,0.,0.,.535]
        if v in (17,18,23):below=[89,0,4.38,.16,0.,.46]
    else:
        below=[22,49,2.95,x,.36,z+.08]
    show_target=v<=4 or 14<=v<=16 or 27<=v<=52
    target=[s for j in range(0,61,3) for s in sample('B',j).root[::2]] if show_target else []
    # D36-38 compare the first sample, even as each clip continues in the top view.
    cursor=round(71*u) if v==40 else (24 if v==41 else 0)
    if v==41:cursor+=round(12*u)
    if v==42:cursor=36
    return dict(view=v,id=i,tick=tick,step=k,t=t,u=u,clip=clip,start=start,
                above=above,below=below,overhead=overhead,root=list(body.root),
                phase=body.phase,left=list(body.left),right=list(body.right),target=target,
                cursor=cursor,blend=smooth(k/12) if v in (47,52) else float(k>=0))


def markers(s,panel):
    return tuple(tuple(s[key][:3]) for key in ('left','right','root'))


def testposes():
    for i,last in TICKS.items():
        test={0,last//4,last//2,3*last//4,last}
        if VIEWS[i] in (2,45,46,47,51,52):
            test.update(t for t in range(last+1) if pose(i,t)['step'] in (-1,0,1,11,12))
        for t in sorted(test):
            yield pose(i,t)
