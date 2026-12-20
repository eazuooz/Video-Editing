"""Cue phase 0..60 drives the film. Clock is the real 60 Hz canal model tick."""
from functools import lru_cache
import blocks135 as m

MODEL=m.report()
CUES=tuple(tuple(range(i,i+3)) for i in (*range(3,33,3),*range(34,52,3),53))
VIEWS={i:v for v,cues in enumerate(CUES,1) for i in cues}
# Independent demonstrations cut back to their own start. The two gate runs
# share exactly the same handle animation and attempted crossing speed.
TIMES={
    1:(0,0,0,0),2:(0,0,40,120),3:(120,120,180,240),
    4:(270,270,270,270),5:(270,270,300,300),
    11:(240,269,270,309),12:(309,309,309,309),
    13:(240,270,270,270),14:(270,309,309,309),
    15:(240,240,270,330),16:(330,360,390,390),17:(270,270,300,300)}
CASES={11:'leak',13:'stale',14:'stale',15:'open',16:'open'}
KEYS=((3,60),(4,60),(5,60),(6,60),(7,60),(8,60),(10,60),(11,60),
      (12,60),(14,60),(15,60),(16,60),(17,60),(19,60),(20,60),(21,60),
      (22,60),(24,60),(25,60),(26,60),(27,60),(28,60),(29,60),(30,60),
      (31,60),(32,60),(34,60),(35,60),(36,60),(37,60),(39,60),(40,60),
      (41,60),(42,60),(43,60),(45,60),(46,60),(47,60),(48,60),(49,60),
      (50,60),(51,60),(53,60),(55,60))


@lru_cache(None)
def state(case,clock):
    return m.frame(case,clock)


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Expected a demonstration cue and integer tick in [0,60]')
    v=VIEWS[i]
    case=CASES.get(v,'closed')
    def tween(a,b):
        return a+((b-a)*min(40,max(0,tick-10))+20)//40
    def from_line(line):
        return i>line or (i==line and tick>=22)
    pos=CUES[v-1].index(i)
    clock=tween(*TIMES.get(v,(0,)*4)[pos:pos+2])
    r=state(case,clock)
    boards=m.readers(case if clock>=m.RELEASE else 'closed')
    pair=6<=v<=8
    face=not ((i==12 and tick>=22) or i==13 or (i==14 and tick<22))
    look=(2 if from_line(25) else 1 if from_line(18) else 0) if pair else 2
    # Only the teaching comparisons hide a layer or show an incomplete rule.
    # The collision map and beam never depend on whether the face is drawn.
    return dict(id=i,view=v,tick=tick,clock=clock,trial=m.CASES.index(case),
                cells=list(boards['picture']),collision=list(boards['collision']),
                lamp=list(boards['lamp']),mini=list(boards['map']),nav=list(boards['route']),
                other=list(m.THIN) if pair else [],lift=[round(y*100) for y in r['lift']],
                handle=r['handle'],face=int(face),look=look,
                reveal=int(pair and from_line(21)),judge=int(pair and from_line(24)),
                highlight=(0 if i==3 else 1 if i==4 else 2) if v<=3 else
                          3 if i in (15,16,17,53,54,55) else 0,
                outputs=(tween(0,5) if i==29 else 0),
                pins=(tween(0,16) if i==30 else tween(16,32) if i==31 else 32) if v==10 else 0,
                showBeam=int(i!=34 or tick>=18),
                showEdge=int(i in (37,38,39,44,45) or i==48 and clock<=309),
                showMap=int(v>=11 and v<=16 and (i!=40 or tick>=50)),
                steps=(tween(0,4) if i==42 else 4 if 43<=i<=45 or i>=47 and v<=16 and clock>=m.RELEASE else 0),
                shadow=int(i==39),marker=int(i==45),cursor=int(i in (28,29,32,41,51)))


_EXTRA={7:(20,40),8:(20,40),10:(23,37),11:(23,37),
        12:(21,22),14:(21,22),16:(20,40),18:(21,22),21:(21,22),
        24:(21,22),25:(21,22),29:(18,26,34,42),30:(20,40),31:(20,40),
        34:(17,18),35:(29,),36:(48,49,50),40:(20,40,49,50),
        42:(20,40),43:(48,49,50),47:(20,40,49,50),
        48:(20,34,35,36,37,40,45),49:(20,40),50:(20,40),54:(20,40)}


def poses():
    return [pose(i,t) for i in VIEWS for t in sorted({0,30,60,*_EXTRA.get(i,())})]
