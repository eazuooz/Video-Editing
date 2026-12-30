"""Local edit clock for the reviewed #118 voice selection, without rendering.

build(selection) accepts the chosen voice, audited words, edit bytes, original
WAV bytes and listening gate from the selection stage. It cannot select takes
or clear an ASR/listening hold. All offsets are global 48 kHz samples or 60 Hz
presentation frames. The model has 61 *states*, not 61 equal speech segments.
"""
from itertools import groupby

from clock130 import boundaries, digest, frame, native, require
import compose118 as view
from heard130 import encode
from revision_clock import marker
import table118 as desk

PLAN = view.PLAN
SAMPLES = (31,34,38)
STEP = 1001
TARGETS = {'G1':(1,12772,500), 'G2':(29,3753,480), 'G3':(66,12402,500)}


def takes_plan():
    return view._json(view.binding.PLAN,PLAN)


def mark(c,words,offset):
    """Only outside edges of recognized words. A noun cannot also be its verdict."""
    main = marker(c,words,c['spokenKo'],offset)
    c.update(changes=main,anchorFrame=main['frame'])
    i = c['id']
    if i in view.inset.PREDICATE:
        result = marker(c,words,view.inset.PREDICATE[i],offset)
        require(main['afterWord']<=result['firstWord'] and main['end48']<=result['start48']
                and main['frame']<result['frame'],f'Separate noun and predicate at {i}')
        c.update(resultChange=result,resultFrame=result['frame'])


def attach_game(group,record):
    """One observed event per window. Consume the contiguous original PTS, including stills."""
    cut, = record['cuts']
    anchor, = record['anchors']
    shot = group[0]['shot']
    ident,focal,x = TARGETS[shot]
    left,right = cut['sourceFrames']
    require([c['id'] for c in group]==record['cues'] and group[0]['id']==ident==anchor['id']
            and all(c['shot']==shot for c in group) and cut['window']==shot+'b'
            and group[0]['changes']['phrase']==anchor['spokenKo']
            and record['confirmed'] and record['localScopeChecked'] and not record['sourceAudio']
            and not record['publicApproval'] and record['holdNativeRepeats']
            and cut['viewport']==[x,232,778,778] and cut['timeBase']==[1,60000]
            and cut['pts']==list(range(left*STEP,right*STEP,STEP))
            and focal==anchor['sourceFrame'] and anchor['sourcePts']==focal*STEP,'Check footage or marker')
    bias = focal-group[0]['anchorFrame']
    first = group[0]['start']
    for c in group:
        begin = bias+c['start']
        stop = begin+c['count']
        require(left<=begin<stop<=right and first==c['start']
                and begin<=bias+c['anchorFrame']<stop,f'Outside reviewed {shot} window')
        c.update(sourcePts=cut['pts'][begin-left:stop-left],sourceSha=record['sha256'],
                 window=cut['window'],viewport=list(cut['viewport']),sourceAudio=False,
                 sourceFrame=bias+c['anchorFrame'])
        first += c['count']
    if shot=='G1':
        require(record['closedRingSample']==12801<stop,'Missing closed button on G1')


def ticks(c):
    """Move the desk, never the voice. A result waits for both speech and its final state."""
    i = c['id']
    first,last = c['start'],c['start']+c['count']-1
    a,b = c['captionStart'],c['captionEnd']-1
    hit,focus = c['anchorFrame'],c['tick']
    require(i in desk.VIEWS and c['shot']==f'D{desk.VIEWS[i]}' and first<=a<=hit<=b<=last
            and type(focus) is int and focus in (0,20,30,60),f'Check desk event at {i}')
    if i not in desk.MOTION:
        return [focus]*c['count']

    # Anchor only changes to the measured words. Interior positions choose
    # whole native states between the endpoints, never fractional pictures.
    if i in SAMPLES:
        # In all three comparisons one second elapses from first to last point.
        # An early noun cannot cause the remaining points to be skipped.
        start = max(a,hit-60)
        require(start+60<=last,f'Not enough time for the one-second path at {i}')
        knots = [(start,0),(start+60,60)]
    elif focus==0:
        knots = [(hit,0),(b,60)]
    elif focus==60:
        knots = [(a,0),(hit,60)]
        if i==65:
            # Preserve every position as the two small drawings slide together.
            knots.insert(1,(hit-15,45))
    elif focus==30:
        knots = [(a,0),(hit,30),(b,60)]
    else:
        # Cue 4 opens on 새 점만. Its first additional copy arrives at the
        # end of that whole phrase. Leave a reading hold on the sixth sheet.
        at = frame(c['changes']['end48'])-1 if i==4 else hit
        end = min(at+40,b-1) if i==4 else b
        knots = [(a,0),(at,20),(end,60)]
    out = [0]*c['count']
    for (f,u),(g,v) in zip(knots,knots[1:]):
        require(first<=f<g<=last and u<v,f'Missing room for a desk event at {i}')
        for n in range(f,g):
            out[n-first] = u+(v-u)*(n-f)//(g-f)
    out[knots[-1][0]-first:] = [60]*(last-knots[-1][0]+1)
    if focus==30:
        require(out.index(30)==hit-first,f'Wrong mid-action word at {i}')
    if i in (3,4,6,27,28,31,34,38,49,56,61,63,65):
        # A spatially smooth slide alone is insufficient. Preserve every
        # distinct packet count on the two papers, including both endpoints.
        def counts(t):
            return tuple(s['count'] for s in desk.pose(i,t)['boards'])
        require({counts(t) for t in out}=={counts(t) for t in range(61)},f'Missed a desk sample at {i}')
    return out


def _checked(voice,report,gate):
    require(voice['n']==report['n']==gate['n']==118 and gate['plan']==report['plan']==PLAN
            and gate['voice']==digest(encode(voice)) and gate['audit']==digest(encode(report))
            and gate['acceptedRaw'] is True and gate['listened'] is True and gate['holds']==[]
            and gate['listen']==report['listen'] and len(gate['listen'])==64
            and gate['reviewed']==report['mapped']==list(range(1,68)), 'Review the selected voice and words')
    ids = [f's{i:02}' for i in range(1,19)]
    require([item['id'] for item in voice['items']]==[row['id'] for row in report['items']]==ids,
            'Expected 18 whole takes')
    unresolved = set()
    for row in report['items']:
        k = row['id']
        require(row['clip']==0 and row['secondMinusFirst']>=-5 and abs(row['relativeDb'])<=5
                and not row['drops'],f'Recheck levels at {k}')
        for hold in row['holds']:
            require(hold in ('tail','channelReadback','longWordGap'),f'Technical hold at {k}')
            unresolved.add((k,hold))
    for rec in gate['resolutions']:
        key = rec['shot'],rec['flag']
        require(key in unresolved and rec['verified'] is True and rec['evidence'].strip(),
                'Unproven listening decision')
        unresolved.remove(key)
    require(not unresolved,'Incomplete listening record')
    for a,b,j in zip(ids[:-1],ids[1:],report['joins'],strict=True):
        require(j['before']==a and j['after']==b and not j['holds'] and abs(j['deltaDb'])<3
                and 0<=j['naturalGapMs']<=650,'Unresolved join before '+b)


def build(selection):
    """Same return contract as shutter_clock117.build. No audio added, trimmed or resampled."""
    voice,report,edits,files,gate = selection
    _checked(voice,report,gate)
    p = takes_plan()
    shots,cues,audio = [],[],[]
    offset = 0
    blocks = groupby(p['lines'],key=lambda line:line['shot'])
    for (name,lines),item,audit in zip(blocks,voice['items'],report['items'],strict=True):
        k = item['id']
        require(k==audit['id'] and item['shot']==audit['shot']==name and item['file']==f'native/{k}.wav',
                'Wrong native take '+k)
        audio.append(native(files[k],item))
        group,words = boundaries(list(lines),item,audit,edits[k],offset)
        for c in group:
            mark(c,words,offset)
        if name in p['gameShots']:
            attach_game(group,p['gameShots'][name])
        else:
            for c in group:
                c['clockFrames'] = ticks(c)
        end = offset+item['samples']
        shots.append(dict(id=k,shot=name,start48=offset,end48=end,start=frame(offset),
                          count=frame(end)-frame(offset),cues=[c['id'] for c in group],
                          file=item['file'],sha256=item['sha256']))
        cues.extend(group)
        offset = end
    raw = b''.join(audio)
    require(len(shots)==18 and len(raw)==offset*2,'Incomplete raw assembly')
    game = sum(c['count'] for c in cues if 'sourcePts' in c)
    job = dict(n=118,plan=PLAN,voice=gate['voice'],audit=gate['audit'],gate=gate,
               rate=48000,samples48=offset,pcmSha=digest(raw),fps=60,frames=frame(offset),
               gameFrames=game,engineFrames=frame(offset)-game,shots=shots,cues=cues,paddingSamples=0,
               sourceAudio=False,localReviewOnly=True,humanApproved=False,videoComplete=False)
    view._validate(job)
    return job,(voice,report,edits),raw
