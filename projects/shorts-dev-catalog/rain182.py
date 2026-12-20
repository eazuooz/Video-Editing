"""Shelter on a wet street. Positions in millimetres and time in sixtieths."""
from functools import lru_cache

HZ=60
ROOF=2370
LAMP=(1320,2400,1350)
EYE=(0,4200,-9000)
CASES=('drop','twins','same','scatter','dry','dark','reflect','pool','ripple','splash','leak','storm')


def reflected_spot(lamp=LAMP,eye=EYE):
    # Mirror the lamp across the floor, intersect the ray with y = 0.
    if lamp[1]<=0 or eye[1]<=0:raise ValueError('Expected an overhead light and observer')
    f=eye[1]/(lamp[1]+eye[1])
    return tuple(round(eye[k]+(lamp[k]-eye[k])*f) for k in (0,2))


def covered(x,z):
    return -3200<=x<=-650 and -580<=z<=1290


def water(x,z):
    # Uneven patch around a drain. Normalised squared distance <= 1.
    return ((x-1040)/1580)**2+((z+850)/1300)**2<=1


@lru_cache(maxsize=16)
def emitters(case):
    # A regular clock, no random sequence or resampling between comparisons.
    if case not in CASES:raise ValueError(case)
    if case in ('drop','twins'):
        return ((1000,-870,5000,125),(-1200,200,4800,160))[:1 if case=='drop' else 2]
    pos=[(1000,-870),(-1200,200),(630,-700),(1480,-950)]
    pos+=[(int((i*4297+98)%6991)-3400,int((i*3629+643)%3817)-1950)for i in range(158)]
    return tuple((x,z,5000 if i==0 or case=='same' else 2520+(i*1901)%3072,
                 125 if i==0 or case=='same' else 91+i*17%85) for i,(x,z)in enumerate(pos))


def drop(emitter,t,roof):
    x,z,height,speed=emitter
    surface=ROOF if roof and covered(x,z) else 0
    period=(height-surface+speed-1)//speed
    age=t%period
    return (x,height-speed*age,z,period,age,surface)


def frame(case,tick):
    if type(tick)!=int or not 0<=tick<=120:raise ValueError(tick)
    sources=emitters(case)
    stage=CASES.index(case)
    rows=[]
    for i,seed in enumerate(sources):
        # Start the two marked drops at the same instant.
        x,y,z,step,age,surface=drop(seed,tick,case=='storm')
        ripple=stage>=8 and not surface and water(x,z) and tick>=step and age<24
        splash=stage>=9 and tick>=step and age<12
        rows.append(dict(x=x,y=y,z=z,base=surface,age=age,cycle=step,
                         radius=25+age*15 if ripple else 0,
                         spray=round(age*(12-age)*1.36) if splash else 0))
    return dict(wet=stage>=5,mirror=stage>=6,pool=stage>=7,roof=case in ('leak','storm'),
                hits=sum(1 for d in rows if tick and not d['age']),
                below=sum(1 for d in rows if d['y']<ROOF and covered(d['x'],d['z'])),
                drops=rows)


def report():
    rows=frame('storm',41)['drops']
    return dict(rate=HZ,thresholdMm=ROOF,first=[r['cycle']for r in frame('twins',0)['drops']],
                lampIntersection=list(reflected_spot()),points=len(rows),
                periodCounts=[len(set(d['cycle']for d in frame(c,0)['drops']))for c in ('same','scatter')],
                underAt40=[frame(k,40)['below']for k in ('leak','storm')],
                anchor41=rows[0],splashPeak=frame('splash',46)['drops'][0]['spray'],
                gameMeasurements=False)
