"""Seek into recorded 120 Hz physics ticks. No predicted ragdoll poses."""
from math import floor

HZ = 120
CUES = ((4,7),(8,10),(11,15),(16,19),(20,22),(23,27),(28,31),(32,37),
        (38,42),(45,47),(48,50),(51,53),(54,56),(57,62),(63,65))
VIEWS = {i:v for v,(a,b) in enumerate(CUES,1) for i in range(a,b+1)}
PAIRS = (('run','carry'),('run','carry'),('carry','carry'),('loose','joined'),
         ('free','free'),('free','stop'),('flat','stairs'),('levelBalls','stepBalls'),
         ('flat','stairs'),('centre','centre'),('centre','high'),('rest','shoulder'),
         ('carry','carry'),('zero','carry'),('flat','stairs'))
TRIALS = dict(run=180,carry=360,zero=360,loose=180,joined=180,free=180,stop=180,
              bend=180,limit=180,flat=600,stairs=600,levelBalls=96,stepBalls=96,
              centre=120,high=120,low=120,rest=120,shoulder=120)
PRE = {'run','carry','zero'}
HINGES = {'free':-30,'stop':-30,'bend':75,'limit':140}
IMPULSES = {'centre':0.,'high':.25,'low':-.25}
BALLS = {'levelBalls','stepBalls'}
# Use one common absolute physics time per pair. "hit" means the first
# observed contact of the nominated trial, not an analytical estimate.
CLOCK = {
    4:(-100,-84),5:(-84,-16),6:(-16,-1),7:(-1,0),8:(0,-2,'carry'),
    9:(-2,9,'carry'),10:(9,86,'carry'),11:(-12,0),12:(0,0),13:(0,0),
    14:(0,0),15:(-2,12,'carry'),16:(0,0),17:(0,38),18:(38,95),19:(95,172),
    20:(0,0),21:(0,0),22:(0,155),23:(0,0),24:(0,0),25:(0,64),26:(64,174),
    27:(0,174),28:(0,0),29:(0,0),30:(0,0),31:(0,0),32:(0,0),33:(0,0),
    34:(0,0,'levelBalls'),35:(0,0,'levelBalls'),36:(0,3,'levelBalls'),
    37:(3,24,'levelBalls'),38:(0,-2,'stairs'),39:(-2,0,'stairs'),
    40:(0,4,'stairs'),41:(4,34,'stairs'),42:(34,190,'stairs'),
    45:(0,0),46:(0,22),47:(22,104),48:(0,24),49:(24,110),50:(0,110),
    51:(0,1),52:(1,8),53:(8,90),54:(-22,-4),55:(-4,0),56:(0,14),
    57:(-28,0),58:(0,1),59:(1,14),60:(-2,0),61:(0,4),62:(4,113),
    63:(0,0,'stairs'),64:(0,115,'stairs'),65:(115,600,'stairs'),
}


def pose(i,tick):
    if type(i) is not int or i not in VIEWS or type(tick) is not int or not 0<=tick<=60:
        raise ValueError('Unknown 119 cue or tick')
    view = VIEWS[i]
    a,b,*event = CLOCK[i]
    left,right = PAIRS[view-1]
    if i==27:
        left,right = 'stop','bend'
    if i==50:
        left,right = 'high','low'
    # 0 means an absolute sample. 1 offsets both endpoints from the hit.
    # 2 ends relative to the hit, 3 starts there and ends on an absolute tick.
    style = 2 if i in (8,34,38) else 3 if i==65 else 1 if event else 0
    return dict(id=i,tick=tick,view=view,left=left,right=right,a=a,b=b,
                event=event[0] if event else '',style=style)


def resolve(row,contacts):
    if row!=pose(row['id'],row['tick']):
        raise ValueError('Stale 119 pose')
    hit = contacts[row['event']] if row['event'] else 0
    a = row['a']+(hit if row['style'] in (1,3) else 0)
    b = row['b']+(hit if row['style'] in (1,2) else 0)
    t = floor((a*(60-row['tick'])+b*row['tick'])/60+.5)
    for k in (row['left'],row['right']):
        if b<a or not (-100 if k in PRE else 0)<=t<=TRIALS[k]:
            raise ValueError((row['id'],k,a,b,hit))
    return t


EXTRA = {6:(56,),7:(59,),9:(10,11),15:(9,),22:(8,),25:(1,10),27:(10,),
         34:(58,),37:(9,12,15,18),39:(59,),40:(15,45),46:(2,3),48:(3,),
         50:(1,),52:(1,),55:(59,),56:(5,),58:(1,),60:(59,),61:(15,),63:(1,)}


def pilot():
    for i in VIEWS:
        for t in sorted({0,30,60,*EXTRA.get(i,())}):
            yield pose(i,t)
