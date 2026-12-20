"""One presentation clock, with the two missed-update and shared maze experiments."""
import flip203 as model


VIEWS={i:i//3 for i in range(3,57)}
STAGES=(
    (110,149,150,174),(0,30,60,120),(60,60,90,120),(120,123,135,150),
    (150,150,150,150),(149,149,150,150),(110,120,123,135),(135,135,149,150),
    (110,123,135,150),(110,123,135,150),(123,135,149,149),(149,149,150,150),
    (150,150,150,150),(150,150,150,150),(120,135,150,180),(150,150,150,180),
    (0,120,240,240),(145,149,150,240),
)
SWITCH=(4,19,26,35,37,40,55)
KEYS=tuple((i,60) for i in VIEWS)+((4,29),(10,30),(12,0),(13,30),(19,29),(26,29),(28,30),
    (32,0),(35,29),(37,29),(40,29),(43,30),(45,0),(47,30),(52,30),(55,29))


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Expected a maze cue and a phase in 0..60')
    v=VIEWS[i]
    start,end=STAGES[v-1][i%3:i%3+2]
    t=(start*(60-tick)+end*tick+30)//60
    return dict(id=i,view=v,tick=tick,clock=t)


def poses():
    rows=[]
    for i in VIEWS:
        ticks={0,30,60}
        if i in SWITCH:
            ticks.update((29,31))
        if pose(i,60)['clock']-pose(i,0)['clock']>1 or i in (32,43):
            ticks.update((10,20,40,50))
        if i in (3,8,10,14,25,32,43,45,46,47,51,52,56):
            ticks.update((5,15,45,55))
        rows.extend(pose(i,t) for t in sorted(ticks))
    return rows


def expected(r):
    i,v,k,t=(r[n] for n in ('id','view','tick','clock'))
    if pose(i,k)!=r:
        raise ValueError('Stale maze clock')
    split=v in (3,4,5,7,8,17) or v==11 and (i!=35 or k<30) or i==41
    if 3<=v<=6:
        case='drift'
    elif v in (2,10) or i==40 and k>=30:
        case='solid'
    elif v in (9,11,13,14):
        case='pixel'
    elif v in (15,16):
        case='fade'
    else:
        case='cut'
    f=model.frame(case,t)
    # Freeze just the simulation during the single-point colour exercise.
    if v==14:
        f['weight60']=0 if i==42 else (k+1)//2 if i==43 else 30
        f['centre']['rgb']=model.mix(*model.ROOF,f['weight60'])
    return dict(sample=f,split=split,tilt=1. if v==2 else k/60 if i==32 else 0.)


def camera(row,j):
    """Input j=0 for the pixel layer and 1 for the solid layer, even when hidden."""
    if type(j)!=int or j not in (0,1):
        raise ValueError('Expected layer 0 or 1')
    e=expected(row)
    a=e['sample']['pixel']
    duo=e['split']
    x=280+j*520 if duo else 540
    w=226 if duo else 435
    scale=.143 if duo else .206
    # Both layers follow the same anchor. Drift must not be hidden by re-centring B.
    wx=min(720,a['x']+600)
    if duo and row['view']!=17:
        # Lock the camera through the 30 lost updates so the paused courier
        # remains still on screen. Follow the corridor only once it resumes.
        wx=-900+40*max(0,row['clock']-90) if row['view']==3 else 300
    wz=a['z']
    tilt=e['tilt'] if j else 0.
    cosine=.72*tilt
    sine=(1-cosine*cosine)**.5
    return dict(cx=x,cy=537,wx=wx,wz=wz,scale=scale,sine=sine,cosine=cosine,
                bounds=[x-w,252,x+w,803])


def project(cam,x,y,z):
    return [cam['cx']+(x-cam['wx'])*cam['scale'],
            cam['cy']-((z-cam['wz'])*cam['sine']+y*cam['cosine'])*cam['scale']]


def payload(row,first=False):
    sample=dict(pose=row)
    if first:
        sample['walls']=[v for rect in model.WALLS for v in rect]
    return sample
