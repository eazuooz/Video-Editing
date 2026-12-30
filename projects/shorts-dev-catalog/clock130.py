"""#130 edit decisions only. No I/O, synthesis, ASR or file creation in build().

Use the exact locked plan, voice result and blind audit JSON bytes. Take and
ASR maps contain native WAV and individual raw JSON bytes keyed s01..s21.
The caller verifies the current project/source locks and raw audit externally
(readback130.inputs and audit). A separate signed-off listening record is
required; the original blind audit must never be rewritten to show approval.
All intervals are [first, stop). Time within a take always includes the
recorded lead, tail and room between words. Only displayed frames are ceiled.
"""
from array import array
from hashlib import sha256
from io import BytesIO
from itertools import groupby
import json
import sys
import wave

from readback130 import align
import score130 as score

PLAN = '5d4c38c4778cf31b45a785a14a169344bf1fd0e7bddd38c3dbd664da98443906'
RATE, FPS = 48000, 60
STEP = RATE // FPS
IDS = [f's{i:02}' for i in range(1,22)]
LINES = list(range(1,61))
# Tick 30 changes a lamp, a visible tap or the inspection result at these
# utterances. A named event must start at a measured, whole ASR word.
LAND = {18:'누르면요',23:'도착하죠',30:'찍으면',37:'완전히',42:'못',44:'눌렀다면',
        45:'찾아야',50:'도착하면',56:'흰점을',57:'안쪽에',58:'바깥이죠'}


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(data):
    return sha256(data).hexdigest()


def frame(sample):
    return (sample + STEP - 1) // STEP


def listening(gate, result, audit, voice_sha, audit_sha):
    """Evidence only clears named listening prompts, never a technical failure."""
    require(gate['n']==audit['n']==result['n']==130 and gate['plan']==audit['plan']==PLAN
            and gate['voice']==audit['voice']==voice_sha and gate['audit']==audit_sha,
            'Wrong reviewed 130 inputs')
    require(gate['acceptedRaw'] is True and gate['listened'] is True and gate['holds']==[]
            and gate['reviewed']==LINES and audit['allBoundaries'] is True and audit['mapped']==LINES,
            'Need accepted listening and all 60 word boundaries')
    require(audit['listened'] is audit['accepted'] is audit['consolidated'] is False
            and not audit.get('holds') and not result.get('holds'), 'Need intact blind audit')
    require(result['nativeRate']==RATE and result['asrRate']==24000 and
            [r['id'] for r in result['items']]==[r['id'] for r in audit['items']]==IDS,
            'Expected 21 uninterrupted native recordings')
    require(result['needsReview']==[i for i in IDS if i in result['needsReview']],
            'Unknown or repeated channel readback')
    pending = set()
    for row in audit['items']:
        ident = row['id']
        require(row['clip']==0 and row['secondMinusFirst']>=-5 and abs(row['relativeDb'])<=5
                and row['drops']==[],f'Unresolved native level at {ident}')
        triggers = set()
        if ident in result['needsReview']:
            triggers.add('channelReadback')
        if not row['tailOk']:
            triggers.add('tail')
        if row['longGaps']:
            triggers.add('longWordGap')
        require(set(row['holds'])==triggers, f'Unresolved signal or word hold at {ident}')
        pending.update(('shot',ident,k) for k in triggers)
    for before, after, join in zip(IDS[:-1],IDS[1:],audit['joins'],strict=True):
        require(join['before']==before and join['after']==after and abs(join['deltaDb'])<3
                and join['naturalGapMs']>=0, f'Invalid transition to {after}')
        require(join['holds']==(['joinGap'] if join['naturalGapMs']>650 else []),
                f'Unresolved join at {after}')
        if join['holds']:
            pending.add(('after',after,'joinGap'))
    require(audit['needsReview']==[x['id'] for x in audit['items'] if x['holds']]
            and audit['joinHolds']==[x['after'] for x in audit['joins'] if x['holds']],
            'Different review list')
    for r in gate.get('resolutions',[]):
        side, = [key for key in ('shot','after') if key in r]
        key = (side,r[side],r['flag'])
        require(key in pending and r['verified'] is True and isinstance(r['evidence'],str)
                and r['evidence'].strip(), 'Unknown or incomplete listening evidence')
        pending.remove(key)
    require(not pending, f'Missing listening evidence: {sorted(pending)}')


def native(file, item):
    require(digest(file)==item['sha256'], 'Native WAV hash changed')
    count = item['samples']
    require(type(count) is int and count>0 and count==item['asrSamples']*2, 'Wrong ASR duration')
    with wave.open(BytesIO(file),'rb') as src:
        require(src.getparams()[:5]==(1,2,RATE,count,'NONE'), 'Expected mono PCM16 at 48 kHz')
        pcm = src.readframes(count)
    require(len(pcm)==count*2,'Truncated native take')
    levels = array('h',pcm)
    if sys.byteorder!='little':
        levels.byteswap()
    low,high = min(levels),max(levels)
    require(-32767<low<=high<32767 and (low or high),'Native clipping or silence')
    return pcm


def boundaries(lines, item, audit, raw_bytes, offset):
    """Return local word references with *global* native-sample and caption clocks."""
    ident, shot = item['id'], item['shot']
    raw = json.loads(raw_bytes)
    text = ' '.join(line['ko'].strip() for line in lines)
    require(raw['scene']==ident and digest(raw_bytes)==audit['asrSha']
            and raw['audio_sha256']==item['asrSha'] and audit['expected']==text
            and audit['recognized']==raw['text'] and audit['samples48']==item['samples'],
            f'Changed ASR or voice at {ident}')
    scene = dict(shot=shot,text=text,cues=lines)
    mapped, words = align(scene,raw,item['asrSamples'])
    gaps = [dict(afterWord=i,gap48=2*(b[1]-a[2])) for i,(a,b) in enumerate(zip(words,words[1:]))
            if 2*(b[1]-a[2])>31200]
    require(gaps==audit['longGaps'],f'Wrong gap evidence at {ident}')
    require(mapped==audit['cues'], f'Word boundaries differ at {ident}')
    cues = []
    for line, match in zip(lines,mapped,strict=True):
        start, end = offset+match['start48'], offset+match['end48']
        a,b = frame(start),frame(end)
        require(a<b, f'No visible word interval at cue {line["id"]}')
        cues.append(dict(**line,take=ident,firstWord=match['firstWord'],afterWord=match['afterWord'],
                         start48=start,end48=end,captionStart=a,captionEnd=b))
    # No silence is created. Keep the preceding visual through each gap, but
    # remove its caption at the end of the last spoken word.
    for i,cue in enumerate(cues):
        start = cue['captionStart'] if i else frame(offset)
        stop = cues[i+1]['captionStart'] if i+1<len(cues) else frame(offset+item['samples'])
        require(start<=cue['captionStart']<cue['captionEnd']<=stop, 'Clipped caption')
        cue.update(start=start,count=stop-start)
    return cues,words


def motion(cue, words, offset):
    """Map the active utterance to model ticks. Never interpolate speech times."""
    i = cue['id']
    a,b = cue['captionStart'],cue['captionEnd']-1
    changes = {}
    knots = [(a,0)]
    if i in LAND:
        # A recognizer may split the named word. Accept it only when both
        # ends coincide with complete tokens, and the assignment is unique.
        hits = []
        for j in range(cue['firstWord'],cue['afterWord']):
            text = ''
            for k in range(j,cue['afterWord']):
                text += words[k][0]
                if text==LAND[i]:
                    hits.append((j,k+1))
                if not LAND[i].startswith(text):
                    break
        require(len(hits)==1,f'Need an unambiguous word edge for cue {i}: {LAND[i]}')
        j,k = hits[0]
        onset = offset+2*words[j][1]
        target = frame(onset)
        require(a<target<b and target<frame(offset+2*words[k-1][2]),f'No visible anchor at {i}')
        changes = dict(firstWord=j,afterWord=k,text=LAND[i],frame=target,start48=onset,tick=30)
        knots.append((target,30))
    knots.append((b,60))
    ticks = [0]*(a-cue['start'])
    for (left,start),(right,end) in zip(knots,knots[1:]):
        require(right>left,f'Insufficient screen time at {i}')
        ticks.extend(start+(end-start)*(n-left)//(right-left) for n in range(left,right))
    ticks.extend([60]*(cue['start']+cue['count']-b))
    # A short cue may skip equivalent normalized ticks, never a distinct
    # physics, display, or decision state in the original model.
    def states(points):
        values = []
        for t in points:
            row = score.pose(i,t)
            state = (row['clock'],score.expected(row))
            if not values or values[-1]!=state:
                values.append(state)
        return values
    require(len(ticks)==cue['count'] and states(ticks)==states(range(61)),
            f'Missing 130 model state in cue {i}')
    return ticks,changes


def game(shot, slot, source, cues):
    """One continuous, muted source range. Preserve the observed event in full."""
    name,n = shot['shot'],shot['count']
    cut, = source['cuts']
    first,stop = slot['span']
    anchor = slot['anchor']
    left,right = slot['frameInspection']
    pts = cut['pts']
    require({'G1':'door','G2':'hall','G3':'wall'}[name]==slot['window']==cut['window']
            and slot['cues']==[c['id'] for c in cues] and source['confirmed'] is True
            and source['localScopeChecked'] is True and source['sourceAudio'] is False
            and source['publicApproval'] is False and source['clip']=='Igctvn6Lfks'
            and [cut['first'],cut['stop']]==slot['span'] and first<=left<=anchor<right<=stop
            and source['frames']==cut['frames']==len(pts)==stop-first
            and cut['timeBase']==[1,15360] and cut['viewport']==[420,0,1080,1080]
            and all(type(t) is int for t in pts) and pts==list(range(pts[0],pts[-1]+256,256)),
            f'Wrong source or cadence at {name}')
    # All inspection frames must be present. The anchor must fall within the
    # span from first spoken word to last release. Prefer the question turn.
    lo = max(first,right-n,anchor-(cues[-1]['captionEnd']-shot['start'])+1)
    hi = min(stop-n,left,anchor-(cues[0]['captionStart']-shot['start']))
    require(lo<=hi,f'{name} cannot fit {n} frames without dropping the event or retiming')
    proposed = anchor-(cues[1]['captionStart']-shot['start'])
    if name=='G2':
        # Prefer to cut before the flash. If impossible, minimize its tail.
        hi = max(lo,min(hi,301-n))
    a = max(lo,min(hi,proposed))
    b = a+n
    segment = pts[a-first:b-first]
    require(len(segment)==n, f'Insufficient source frames at {name}')
    shot.update(window=cut['window'],sourceFirst=a,sourceStop=b,sourceSha=source['sha256'],
                clip=source['clip'],anchor=anchor,anchorFrame=shot['start']+anchor-a,
                frameInspection=slot['frameInspection'],viewport=cut['viewport'],
                timeBase=cut['timeBase'],postFlash=(name=='G2' and b>301),sourceAudio=False)
    for cue in cues:
        k = cue['start']-shot['start']
        subset = segment[k:k+cue['count']]
        require(len(subset)==cue['count'],f'Invalid game range at {cue["id"]}')
        cue.update(window=cut['window'],sourcePts=subset,scale='1/15360',sourceAudio=False)


def build(plan_bytes, result_bytes, audit_bytes, asr_by_id, takes_by_id, gate):
    """Return (job, first-use pose list, mono PCM16LE). No writing or playback.

    Gate keys n, plan, voice, audit pin episode and exact file SHA-256s.
    Approval needs listened and acceptedRaw true, reviewed [1..60], holds []
    and one verified resolution per listening flag. Each has shot='sXX' (or
    after='sXX' for a join), flag, verified=True and an evidence note.
    This caller-supplied record is not proof of listening by the clock.
    """
    try:
        require(digest(plan_bytes)==PLAN,'Wrong locked plan')
        plan,result,audit = map(json.loads,(plan_bytes,result_bytes,audit_bytes))
        voice_sha,audit_sha = digest(result_bytes),digest(audit_bytes)
        listening(gate,result,audit,voice_sha,audit_sha)
        require(set(asr_by_id)==set(takes_by_id)==set(IDS),'Need every ASR and take by ID')
        rows,shots,cues,parts = [],[],[],[]
        offset = 0
        groups = groupby(plan['lines'],key=lambda r:r['shot'])
        for (name,group), item, report in zip(groups,result['items'],audit['items'],strict=True):
            ident = item['id']
            require(item['shot']==report['shot']==name and item['file']==f'native/{ident}.wav'
                    and item['asrFile']==f'asr/chunks/{ident}-scene.wav',f'Shot mismatch at {ident}')
            parts.append(native(takes_by_id[ident],item))
            stop = offset+item['samples']
            lines = list(group)
            block,words = boundaries(lines,item,report,asr_by_id[ident],offset)
            shot = dict(id=ident,shot=name,start48=offset,end48=stop,start=frame(offset),
                        count=frame(stop)-frame(offset),cues=[c['id'] for c in block],
                        file=item['file'],sha256=item['sha256'])
            if name.startswith('G'):
                game(shot,plan['sourceSlots'][name],plan['gameShots'][name],block)
            else:
                for cue in block:
                    i = cue['id']
                    require(name==f'D{score.VIEWS[i]}', f'Unexpected Unity view at {i}')
                    ticks,changes = motion(cue,words,offset)
                    index,views = {},[]
                    for local,t in enumerate(ticks):
                        if t not in index:
                            index[t] = len(rows)
                            rows.append(score.pose(i,t))
                        views.append([name,local,index[t]])
                    cue.update(clockFrames=ticks,views=views,changes=changes)
            shots.append(shot)
            cues.extend(block)
            offset = stop
        pcm = b''.join(parts)
        total = frame(offset)
        require([c['id'] for c in cues]==LINES and len(pcm)==offset*2
                and sum(c['count'] for c in cues)==sum(s['count'] for s in shots)==total,
                'Incomplete display or source coverage')
        game_frames = sum(s['count'] for s in shots if s['shot'].startswith('G'))
        score_data = ''.join(json.dumps(p,separators=(',',':'))+'\n' for p in rows).encode()
        job = dict(n=130,plan=PLAN,voice=voice_sha,audit=audit_sha,gate=gate,
                   frames=total,fps=FPS,samples48=offset,rate=RATE,pcmSha=digest(pcm),
                   gameFrames=game_frames,engineFrames=total-game_frames,
                   poseCount=len(rows),scoreSha=digest(score_data),fullFrameLog=plan['fullFrameLog'],
                   shots=shots,cues=cues,paddingSamples=0,sourceAudio=False,localReviewOnly=True,
                   humanApproved=False,videoComplete=False)
        return job,rows,pcm
    except (KeyError,TypeError,IndexError,EOFError,wave.Error,OverflowError) as exc:
        raise ValueError(f'Invalid 130 evidence: {exc}') from exc
