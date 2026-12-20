"""Episode 115. Seekable teaching clock. A visit, a turn and a film frame are distinct."""
from math import cos, floor, radians, sin

import hourglass115 as h

VIEWS = {i:v for v,(a,b) in enumerate(h.CUES,1) for i in range(a,b+1)}
PASSES = {k:r for group in h.model().values() for k,r in group['passes'].items()}


def ease(x):
    x = min(1.,max(0.,x))
    return x*x*(3.-2.*x)


def track(t, *knots):
    for (a,x),(b,y) in zip(knots,knots[1:]):
        if t <= b:
            return x+(y-x)*ease((t-a)/(b-a))
    return knots[-1][1]


def drop(t, index):
    # Two half-cue passes reach t=58 before switching to the next order.
    return track(t,(0,0),(12,index),(38,index+1),(56,12))


def falling(t):
    """Five moves in one pass. Dwell on x=4 rather than advancing one row per frame."""
    knots = [(0,40)]
    for j in range(5):
        knots.extend([(j*22+13,41+9*j),(j*22+22,49+9*j)])
    return track(t,*knots,(120,99))


def seek(i,t):
    # A negative visit count means the input has not yet registered.
    # Fractions interpolate only the drawing of an in-progress visit.
    if i <= 5:
        return 'suspended', -1 if i==3 or i==4 and t<45 else 0
    if i < 8:
        return 'straight',0 if i==6 else track(t,(9,0),(47,1))
    if i == 8:
        return 'diagonal',track(t,(14,0),(48,1))
    if i <= 10:
        return 'sand',0 if i==9 else track(t,(6,0),(31,1))
    if i == 11:
        return 'water',track(t,(11,0),(48,1))
    if i == 12:
        return 'down',-1 if t<24 else track(t,(24,0),(60,40))
    if i <= 15:
        return 'down',falling(t*2 if i==15 else t+60*(i-13))
    if i <= 18:
        return 'up',track((i-16)*60+t,(0,0),(58,58),(92,59),(130,99))
    if i <= 21:
        k = (i-19)*60+t
        if k<152:
            return 'marked',track(k,(0,0),(60,40),(96,41),(120,49),(130,50),(151,99))
        return 'later',track(k,(152,0),(159,49),(170,50),(180,99))
    if i <= 26:
        return 'closed',track((i-24)*60+t,(60,0),(92,58),(103,59),(116,99))
    if i <= 30:
        return ('first' if i<29 else 'second'),(-1 if i==27 and t<45 else 0)
    if i <= 32:
        return 'manual',(-1 if i==31 and t<25 else 0 if i==31 else track(t,(4,0),(40,1)))
    if i <= 37:
        return 'full',(-1 if i==33 and t<45 else 0 if i<37 else
                       track(t,(0,0),(12,58),(44,59),(56,99)))
    if i <= 39:
        return 'pass2',0 if i==38 else drop(t,4)
    if i == 40:
        return ('pass3' if t<30 else 'pass4'),drop((t if t<30 else t-30)*2,4)
    if t<30:
        return 'pass5',drop(2*t,4)
    if t<52:
        return 'pass6',track(t,(30,0),(46,12))
    return 'pass7',0


def pose(i,tick):
    if type(i) is not int or i not in VIEWS or type(tick) is not int or not 0<=tick<=60:
        raise ValueError('Expected a 115 demonstration cue and tick 0..60')
    op,at = seek(i,tick)
    opening = 1. if PASSES[op]['before']['gateOpen'] else 0.
    if i==3:
        opening = 0.
    elif i in (4,12,27,33):
        opening = ease(tick/(24 if i==12 else 45))
    # Align the two independent x=4 visits for the first pass, preserving both orders.
    other = -1
    if op=='full' and at>=0:
        other = at*7/58 if at<58 else 7+at-58 if at<=59 else 8+(at-59)/40
    zoom = ease(tick/60) if i==3 else 1.
    return dict(id=i,tick=tick,view=VIEWS[i],op=op,door=round(opening,5),
                visit=round(at,5),other=round(other,5),zoom=round(zoom,5))


def index(p):
    return p[0]+9*p[1]


def expected(row, second=False):
    if row != pose(row['id'],row['tick']) or second and row['view']!=10:
        raise ValueError('Wrong clock or extra board')
    op = 'near' if second else row['op']
    rec = PASSES[op]
    visit = row['other'] if second else row['visit']
    start = rec['before']
    _,kind,p = start['particles'][0]
    ready = visit>=0
    order = rec['order'] if ready else []
    count = max(0,floor(visit))
    if count>len(order):
        raise ValueError('Too many visits')
    done = ready and count==len(order)
    path = {a:b for _,a,b in rec['moves']}
    passed = set(order[:count])
    active = None if not ready or done else order[count]
    checked = sum(p in passed for _,p in rec['processed'])
    skipped = sum(p in passed for _,p in rec['skipped'])
    moves = 0
    following = set()
    for a in order[:count]:
        if a in path:
            p = path[a]
            following.update(h.region(a)|h.region(p))
            moves += 1
    q = path[p] if active==p and p in path else p
    x,y = (a+(b-a)*(visit-count) for a,b in zip(p,q))
    return dict(op=op,turn=rec['turn'],open=bool(start['gateOpen'] and row['door']==1),
                gap=start['sideGap'],water=kind==h.WATER,ready=ready,done=done,
                order=list(map(index,order)),visits=count,processing=index(active) if active else -1,
                processed=checked,skipped=skipped,moves=moves,following=sorted(map(index,following)),
                cell=index(p),x=x,y=y,dot=row['view']==6 and checked>0)


def camera(row, state, panel, second=False):
    if panel==1:
        return dict(yaw=0,pitch=0,focus=5,px=803 if second else 277 if row['view']==10 else 540,scale=45)
    if panel!=0 or second:
        raise ValueError('Unknown camera')
    return dict(yaw=17-8*row['zoom'],pitch=8,focus=min(8.25,max(4.5,state['y'])),
                px=695,scale=84+17*row['zoom'])


def project(cam,x,y,z=0):
    a,b = map(radians,(cam['yaw'],cam['pitch']))
    u,v = (x-4)*cos(a)-z*sin(a), (x-4)*sin(a)+z*cos(a)
    return [cam['px']+u*cam['scale'],270+((y-cam['focus'])*cos(b)-v*sin(b))*cam['scale']]


def anchors(row,state,panel,second=False):
    cam = camera(row,state,panel,second)
    door = row['door']
    dx = -2.62*ease((door-.33)/.67) if panel==0 else 0
    z = -1.18*ease(door/.33) if panel==0 else 0
    return dict(grain=project(cam,state['x'],state['y']),
                gate=project(cam,4,5),drawer=project(cam,4+dx,5,z),
                origin=project(cam,4,4),last=project(cam,4,9),scale=cam['scale'])


EXTRA = {4:(14,22,44,45),7:(28,),8:(31,),11:(29,),12:(23,24),
         13:(6,13,28,35,50,57),14:(12,19,34,41),15:(7,18,29,40,51),
         17:(15,32),20:(18,36),21:(9,10,31,32,39,45,50),27:(22,44,45),
         31:(24,25),32:(22,),33:(22,44,45),37:(12,28,44),39:(12,25,38),
         40:(12,29,42),41:(12,29,46,51,52)}


def pilot():
    for i in VIEWS:
        for tick in sorted({0,30,60,*EXTRA.get(i,())}):
            yield pose(i,tick)
