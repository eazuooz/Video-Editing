"""Timing only. Pose windows include close inspection and replays, not a soundtrack clock."""
import math
import beat151 as model

VIEWS={i:i//3 for i in range(3,57)}
CUES=tuple(VIEWS)
KEYS=tuple((i,60) for i in VIEWS)
# Each row is the shared start, two boundaries, and inclusive end of three cues.
WINDOWS=(
    (68,72,75,78), (0,15,45,75), (0,12,47,90),
    (0,15,45,80), (72,75,77,78), (75,76,77,79),
    (0,45,70,73), (71,73,74,75), (68,71,73,74),
    (75,80,82,84), (0,16,45,90), (0,45,73,84),
    (66,69,72,78), (78,79,81,83), (0,14,24,51),
    (0,51,78,90), (0,45,72,85), (70,72,75,78))
PAIRS=(('watch','count'),('covered_watch','covered_count'),('early','late'),
       ('covered_count','lag'))
# Sound belongs only on an unretimed model pass. One lane at a time prevents
# duplicated taps or a second key noise masking a small offset.
LISTEN={3:1,11:1,16:1}
ACCENTS={3:(71,),4:(73,74),5:(76,77),10:(14,15,44,45),11:(74,75,76,77,78),12:(14,),13:(44,),14:(74,75),
         15:(74,),17:(77,),21:(14,15,44),23:(71,72),24:(72,),28:(72,),
         31:(81,),32:(83,),33:(14,15),34:(44,),35:(71,72,74,75,80,81,84,85,86,87),
         41:(74,75,77),46:(15,20,21),47:(44,45,50),48:(15,21,45),49:(72,74,75,77),
         50:(80,81,82,86,87),53:(74,75,80,81,84),55:(73,74),56:(76,77)}


def pair(view):
    if type(view) is not int or view not in range(1,19):
        raise ValueError('unknown bench setup')
    return PAIRS[1 if view in (9,10,11,12,17) else 2 if view in (13,14)
                 else 3 if view in (15,16) else 0]


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or tick not in range(61):
        raise ValueError('unknown beat cue')
    v=VIEWS[i]
    a,b=WINDOWS[v-1][i%3:i%3+2]
    return dict(id=i,view=v,tick=tick,clock=a+((b-a)*tick+30)//60)


def poses():
    rows=[]
    for i in CUES:
        seq=[pose(i,t) for t in range(61)]
        ticks={0,30,60}
        for f in ACCENTS.get(i,()):
            ticks.add(next(p['tick'] for p in seq if p['clock']==f))
        rows.extend(seq[t] for t in sorted(ticks))
    return rows


def expected(row):
    if row!=pose(row['id'],row['tick']):
        raise ValueError('changed beat pose')
    f=row['clock']
    result=[]
    for mode in pair(row['view']):
        s=model.frame(mode,f)
        r=model.plan(mode)
        a,b=r['heard']
        result.append(dict(first=a,second=b,command=r['start'],strike=r['press'],
                           hidden=int(s['hidden']),lamp=int(s['lamp']),visible=int(s['visible']),
                           seen=int(s['seen']),heard=s['heard'],travel=s['travel'],
                           contact=int(s['contact']),pressed=int(s['pressed']),
                           error=r['errorSamples'] if s['pressed'] else 0))
    return result


def mix_plan(view,origin=0):
    """Cue sheet, not PCM. Align origin to frame 0 of this view, then keep 400 samples/frame."""
    if type(view) is not int or view not in LISTEN or type(origin) is not int or origin<0:
        raise ValueError('use a continuous unretimed listening pass')
    lane=LISTEN[view]
    case=pair(view)[lane]
    return dict(view=view,lane=lane,case=case,rate=model.RATE,origin=origin,
                length=(WINDOWS[view-1][-1]+1)*model.STEP,
                events=[dict(kind=e['kind'],sample=origin+e['sample']) for e in model.events(case)])


def tap_sample(kind,age):
    """For a future authorized mix only. Single mono sample at age from the event onset."""
    if kind not in ('cue1','cue2','key') or type(age) is not int:
        raise ValueError('expected an event name and an integer sample offset')
    if not 0<=age<1920:
        return 0.0
    # Two pitched wooden taps and a shorter, lower contact sound. No input recordings.
    frequency={'cue1':760,'cue2':960,'key':360}[kind]
    t=age/model.RATE
    phase=2*math.pi*frequency*t
    decay=125 if kind=='key' else 80
    return (.25*math.cos(phase)+.10*math.cos(2.71*phase))*math.exp(-decay*t)*(1-age/1920)
