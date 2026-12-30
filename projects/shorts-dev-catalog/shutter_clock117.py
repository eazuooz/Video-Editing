"""A single presentation clock for Forza and the measured shutter model.

Input: selected, listened takes with checked whole-word ASR records. Each
road/rotor sweep runs only once, one tick per frame. A reading hold uses
the first or last state, never a repeated motion loop. No file outputs.
"""
from itertools import groupby

import bind117
import exposure_cues117
import score117
from clock130 import boundaries, native, frame, digest, require
from revision_clock import marker
from series import P, read, sha

PLAN = '4c240991fab1c7d6fa0b985243f82559d0feb2adcdae8150f0ff681a7a707c0e'


def takes_plan():
    require(sha(bind117.PLAN)==PLAN, 'Recheck the shutter lesson')
    return read(bind117.PLAN)


def ticks(c):
    """No time scaling for the speed, sample-spacing or shutter experiments."""
    i = c['id']
    a, count, hit = c['start'], c['count'], c['anchorFrame']
    require(i in score117.VIEWS and c['shot']==f'D{score117.VIEWS[i]}'
            and a<=c['captionStart']<=hit<c['captionEnd']<=a+count, 'Bad demonstration cue')
    view = score117.VIEWS[i]
    if i in (32,33):
        return [0]*count
    if view in (14,15) or (view in (2,3,4,5,13) and i not in (6,10,16,21,56)):
        return [30]*count
    # For the parked camera the star goes by once, 20 photographed steps at 30 Hz.
    end = 40 if i==34 else 60 if i in (6,10,16,21,56) else 59
    # Stop at the anchor for 51 until the faster wheel is actually mentioned.
    if i==51:
        start = hit
    else:
        start = max(a,min(hit-end//2,a+count-end-1))
    return [min(end,max(0,f-start)) for f in range(a,a+count)]


def mark(c,words,phrases,offset):
    phrase,earlier = phrases[c['id']]
    main = marker(c,words,phrase,offset)
    c.update(changes=main,anchorFrame=main['frame'])
    if earlier:
        first = marker(c,words,earlier,offset)
        require(first['afterWord']<=main['firstWord'] and first['end48']<=main['start48']
                and first['frame']<main['frame'],'The rate and angle need separate words')
        c.update(firstChange=first,firstFrame=first['frame'])


def attach_game(group,record):
    """Back up from the one observed frame, then use the real PTS in order."""
    cut, = record['cuts']
    anchor, = record['anchors']
    reference, = [c for c in group if c['id']==anchor['id']]
    require(record['cues']==[c['id'] for c in group] and reference['changes']['phrase']==anchor['spokenKo']
            and cut['timeBase']==[1,15360] and record['confirmed'] and record['localScopeChecked']
            and not record['sourceAudio'] and not record['publicApproval'], 'Wrong footage or speech')
    left,right = cut['sourceFrames']
    bias = anchor['sourceFrame']-reference['anchorFrame']
    require(cut['pts']==list(range(left*256,right*256,256))
            and anchor['sourceFrame']*256==anchor['sourcePts'], 'Unstudied cadence')
    for c in group:
        f = bias+c['start']
        end = f+c['count']
        require(left<=f<end<=right, f"Voice spans beyond the inspected {c['shot']} clip")
        c.update(sourcePts=cut['pts'][f-left:end-left],sourceSha=record['sha256'],
                 sourceFrame=bias+c['anchorFrame'],viewport=cut['viewport'],sourceAudio=False)
    if 'pointerFrames' in record:
        lo,hi = record['pointerFrames']
        require(lo<=anchor['sourceFrame']<hi<=right, 'Unobserved left car')


def build(selection):
    """selection is the result of verifying all original/pickup inputs and listening notes."""
    voice,report,edits,files,gate = selection
    p = takes_plan()
    require(voice['n']==report['n']==gate['n']==117 and gate['plan']==report['plan']==PLAN
            and gate['listened'] is True and gate['acceptedRaw'] is True and gate['holds']==[]
            and gate['reviewed']==report['mapped']==list(range(1,72)), 'Review first')
    phrases = exposure_cues117.phrases(p)
    shots,cues,audio = [],[],[]
    offset = 0
    blocks = groupby(p['lines'],key=lambda c:c['shot'])
    for (name,lines),item,audit in zip(blocks,voice['items'],report['items'],strict=True):
        k = item['id']
        require(k==audit['id']==f's{len(shots)+1:02}' and name==item['shot']==audit['shot'], 'Wrong take')
        audio.append(native(files[k],item))
        group,words = boundaries(list(lines),item,audit,edits[k],offset)
        for c in group:
            mark(c,words,phrases,offset)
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
    require(len(shots)==19 and len(raw)==offset*2 and cues[0]['start']==0
            and all(x['start']+x['count']==y['start'] for x,y in zip(cues,cues[1:]))
            and sum(c['count'] for c in cues)==frame(offset),'Gap in picture or audio')
    game = sum(c['count'] for c in cues if 'sourcePts' in c)
    job = dict(n=117,plan=PLAN,voice=gate['voice'],audit=gate['audit'],gate=gate,
               rate=48000,samples48=offset,pcmSha=digest(raw),fps=60,frames=frame(offset),
               gameFrames=game,engineFrames=frame(offset)-game,shots=shots,cues=cues,paddingSamples=0,
               sourceAudio=False,localReviewOnly=True,humanApproved=False,videoComplete=False)
    return job,(voice,report,edits),raw
