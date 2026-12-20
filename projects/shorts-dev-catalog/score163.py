"""Each pair shares an integer clock. The two channels have identical scales."""
import borrow163 as model

CUES=tuple(range(3,57))
VIEWS={i:i//3 for i in CUES}
KEYS=tuple((i,60) for i in CUES)
WINDOWS=(
    ('turtle','bird',0,30,60,90),
    ('turtle','button',30,50,60,91),
    ('turtle','button',68,75,84,97),
    ('turtle','button',55,60,104,120),
    ('turtle','shared',0,29,60,120),
    ('shared','dry',30,45,60,120),
    ('shared','short',60,78,90,115),
    ('button','shared',30,60,85,120),
    ('shared','late',0,30,60,120),
    ('shared','late',116,120,120,150),
    ('turtle','shared',15,30,68,105),
    ('turtle','wrong',90,120,149,150),
    ('turtle','wrong',150,179,180,240),
    ('wrong','shared',0,20,30,150),
    ('wrong','shared',175,180,193,210),
    ('wrong','shared',210,240,240,240),
    ('bird','shared',151,180,210,240),
    ('turtle','shared',30,90,150,210))
EXTRA={7:(59,),8:(61,),12:(59,),14:(119,),16:(30,31,59),17:(61,90,119),
       20:(61,90,119),22:(89,),23:(91,),28:(59,),29:(61,90,119),
       30:(119,),32:(121,149),41:(181,210,239),
       44:(32,60,118,120,148),45:(179,),46:(181,),47:(209,),48:(211,239),
       52:(181,209),53:(211,239),55:(119,120,149),56:(179,180,181)}
MOTIONS=('idle','missing','dry','paddle','flap','crawl')
SLOTS=('flap','crawl','ripple')


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Bad demonstration cue or phase')
    view=VIEWS[i]
    top,bottom,*times=WINDOWS[view-1]
    a,b=times[i%3:i%3+2]
    return dict(id=i,view=view,tick=tick,clock=(a*(60-tick)+b*tick+30)//60,
                upper=model.CASES.index(top),lower=model.CASES.index(bottom))


def poses():
    rows=[]
    for i in CUES:
        times={0,30,60}
        for target in EXTRA.get(i,()):
            times.add(next(t for t in range(61) if pose(i,t)['clock']==target))
        rows.extend(pose(i,t) for t in sorted(times))
    return rows


def pair(row):
    if row!=pose(row['id'],row['tick']):
        raise ValueError('Incorrect canal pair')
    return tuple(model.frame(model.CASES[row[k]],row['clock']) for k in ('upper','lower'))


def expected(row):
    def state(f):
        return dict(slot=SLOTS.index(f['slot']),motion=MOTIONS.index(f['motion']),
                    **{k:int(f[k]) for k in ('ripple','paddle','modeLeft','actionLeft','wet','xCm',
                                              'yCm','pressed','elapsed','waterEndCm','stepCm','cancelled')})
    return [state(f) for f in pair(row)]
