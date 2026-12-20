"""Silent bell pilot. Video ticks, local emphasis and sample positions never share a unit."""
import bell136 as model

VIEWS={i:i//3 for i in range(3,54)}
KEYS=tuple((i,60) for i in VIEWS)
DISTANCES=(34.3,343.,400.)
DIRECTIONS=('ahead','right','behind','left')
FRAMES={1:(-12,-6,0,0),2:(0,3,5,6),3:(0,30,59,60),4:(0,60,69,70)}
REPORT=model.report()
# Each row uses the same scale. A zero-length bar still has its endpoint dot.
TIME=(210,910,70)
BARS=(280,880)
ROWS=(675,799)


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Expected demonstration cue and integer phase 0..60')
    v=VIEWS[i]
    t=min(48,max(0,tick-6))
    frame=0
    if v in FRAMES:
        a,b=FRAMES[v][i%3:i%3+2]
        frame=a+((b-a)*t+24)//48
    # Absolute distances use tenths of a metre. Side changes are cuts.
    metres=400 if v in (4,5) else 343 if v in (3,6,7) else 34.3
    bearing=-1
    if v>=10:
        bearing=0 if v==13 else 2 if 14<=v<=16 else 3 if i==38 else 1
    return dict(id=i,view=v,tick=tick,clock=frame,tenths=round(metres*10),
                direction=bearing,focus=(i%3)*48+t)


def wave(row):
    if row['view']>4 or row['clock']<0:
        return None
    return model.wavefront(row['tenths']/10,row['clock'])


def stereo(row):
    if row['direction']>=0:
        return REPORT['angles'][DIRECTIONS[row['direction']]]


def chart(row):
    v=row['view']
    if v<=4:
        return (0.,float(max(0,row['clock']))),0.,70.
    if v<=7:
        base=REPORT['near']
        far=REPORT['far']
        natural=base['physicalDb']-far['physicalDb']
        chosen=base['designedDb']-far['designedDb']
        if v==5:
            return (0.,-REPORT['referenceComparison']['physicalDb']),0.,60.
        return ((0.,natural) if v==6 else (natural,chosen)),0.,30.
    if v<=9:
        high=REPORT['brightHighToLowDb' if v==8 else 'dullHighToLowDb']
        return (0.,float(high)),-30.,0.
    return tuple(float(x) for x in stereo(row)['relativeOnsets']),0.,24.


def markers(row):
    data,lo,hi=chart(row)
    a,b=TIME[:2] if row['view']<=4 else BARS
    return [a+(x-lo)*(b-a)/(hi-lo) for x in data]


def fixture(row):
    # Native PNG positions. The head of the sensor pair is greatly enlarged.
    if row['view']<10:
        return [234.,393.,203.]
    return ([540.,269.,106.],[858.,385.,174.],[540.,508.,106.],[222.,385.,174.])[row['direction']]


def expected(row):
    if row!=pose(row['id'],row['tick']):
        raise ValueError('Changed time, location or visual cue')
    state=wave(row)
    ears=stereo(row)
    v,k=row['view'],row['clock']
    path=model.distance_model(row['tenths']/10)
    levels,lo,hi=chart(row)
    phase=min(1,abs(k)/12)
    strike=-32.*phase*(2-phase) if v<=4 else -32.
    p=0. if not state else min(1.,state['radius']/path['distance'])
    return dict(bell=fixture(row),hammer=strike,flash=int(v<=4 and k==0),
                light=int(bool(state)),audible=int(bool(state and state['audibleOnsetReached'])),
                elapsed=k*800 if v<=4 and k>=0 else -1,
                arrival=path['samples'] if v<=4 else -1,
                radius=state['radius'] if state else 0.,progress=234.+622.*p,
                limits=[lo,hi],values=list(levels),marks=markers(row),
                lr=list(ears['samplesLR']) if ears else [],source=list(ears['source']) if ears else [],
                paths=list(ears['paths']) if ears else [],partialHz=list(REPORT['partialsHz']) if v in (8,9) else [],
                folds=max(0,v-14) if v in (15,16) else 0)


def poses():
    out=[]
    for i,v in VIEWS.items():
        samples={0,30,60}
        if v<=4:
            samples.update((15,45))
        if i==12:
            samples.update((7,53))
        out.extend(pose(i,t) for t in sorted(samples))
    return out
