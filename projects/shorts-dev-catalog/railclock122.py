"""Episode 122 event scheduling. No estimated word times or replay of the train."""
import flight122 as train
from flight110 import word_edges
import score122 as score
from series import P,read,sha

SCRIPT=P/'drafts/122-story-v1.json'
SCRIPT_SHA='c45710bb5197a0dbf6e72de07bc80b81d2578781e06ccd592b46ee6e59da25f0'
EDGE_SHA='d2ed44734d34a94043181ec1b96fcd98858120be58b69d96a2fa0d082740e3b5'
# These are the first native ticks on which each illustrated change occurs.
# The brief hitch uses the last (largest) visible delay instead.
EVENTS={
    11:(27,('뒤처지죠',)),
    45:(54,('십삼','13','십삼미터에선','13미터에선','13m에선')),
    61:(30,('여섯','6','여섯채가','6채가')),
    63:(45,('나와','나와버려요')),
    66:(45,('두','2','두채','2채')),
    68:(30,('다음','다음풍경을'))
}


def inputs():
    story=read(SCRIPT)
    if (not __debug__ or sha(SCRIPT)!=SCRIPT_SHA or sha(P/'flight110.py')!=EDGE_SHA
            or any(sha(P/k)!=h for k,h in story['inputs'].items())):
        raise ValueError('Check 122 story and cameras')
    live=train.report()
    if live['windows']!=story['motion']['windows'] or live['source']!=story['motion']['game']:
        raise ValueError('Game windows changed')
    return story


def event(i,words):
    tick,forms=EVENTS[i]
    tokens=[w[1].strip('.,?!…“”') for w in words]
    found=[]
    for j,t in enumerate(tokens):
        if t not in forms:
            continue
        # Both counters use 두. Only the one naming houses is the second house.
        if i==66 and t in ('두','2') and tokens[j+1:j+2]!=['채']:
            continue
        found.append((words[j][0],words[j][2]))
    if len(found)!=1:
        raise ValueError((i,'Check word for the visible event',found))
    idx,frame=found[0]
    if i==45:
        first=[w for w,t in zip(words,tokens) if t in ('십일','11','십일미터에선','11미터에선','11m에선')]
        if len(first)!=1 or first[0][3]>frame:
            raise ValueError('Need separate 11 and 13 metre readings')
    return dict(id=i,word=idx,frame=frame,tick=tick)


def timing(i,raw,samples,count):
    """Schedule native poses at real Korean word boundaries. Hold the endpoints in silence."""
    if i not in EVENTS or type(count)!=int or samples>400*count:
        raise ValueError('Use a complete event take')
    edges,words=word_edges(raw,samples)
    anchor=event(i,words)
    last=edges['release']-1
    key=anchor['frame']
    if not edges['start']<key<last<count:
        raise ValueError('Need speech on each side of the cue')
    # Change only the simulation clock. No pixels or spoken intervals are interpolated.
    # Line 11 uses every native tick during the transient. Other changes are discrete.
    split=anchor['tick']
    start=edges['start']
    if i==45:
        # Hold 11 m for the whole first number, then show the repeated crossings.
        first=next(w for w in words if w[1].strip('.,?!…') in
                   ('십일','11','십일미터에선','11미터에선','11m에선'))
        start=first[3]-1
        if key-start<10:
            raise ValueError('Need the intermediate return to 11 m before 13 m')
    limits=[(start,0),(key,split),(last,60)]
    clock=[0]*count
    for (a,u),(b,v) in zip(limits,limits[1:]):
        for f in range(a,b):
            clock[f]=u+(f-a)*(v-u)//(b-a)
    clock[last:]=[60]*(count-last)
    if clock.index(split)!=key:
        raise ValueError('Anchor drift')
    if i==11:
        if not set(range(14,29))<=set(clock):
            raise ValueError('Hitch would skip a native delay step')
    else:
        indices={score.pose(i,k)['index'] for k in clock}
        if indices!={score.pose(i,k)['index'] for k in range(61)}:
            raise ValueError('The spoken interval loses a train state')
    return clock,anchor


def shade_start(take54,pause,take55,raw55):
    """Choose the voice lead within 160 slots. The bridge footage never moves."""
    if any(type(q)!=int for q in (take54,take55,pause)) or min(take54,take55)<=0 or pause<0:
        raise ValueError('Need two complete takes and a measured pause')
    _,words=word_edges(raw55,take55)
    hits=[w for w in words if w[1].strip('.,?!…') in ('그늘','그늘이')]
    if len(hits)!=1:
        raise ValueError('Check the shade word')
    at=(take54+399)//400+pause
    room=160-at-(take55+399)//400
    # From +62 to +71 on the retained G2a sheet, track luma stays below 20,
    # with the distant gap still bright. Aim at the darkest part, +65.
    first=at+hits[0][2]
    lead=min(room,max(0,94-first))
    if lead<0 or not 88<=first+lead<108:
        raise ValueError('Retake the short bridge lines. Keep speed and both complete takes.')
    return dict(lead=lead,start55=at+lead,shadeFrame=first+lead,word=hits[0][0],
                originalIndex=18+(first+lead)//2)


def game_pts():
    log,shots=train.inventory()
    return {s['key']:[log['shots'][s['key']]['pts'][j] for j in train.mapping(log,s)] for s in shots}
