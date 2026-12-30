"""Forza #117. Validate recorded game windows before using revised_game.Reader.

index is metadata only. Inside the existing production guard use
    rows = game117.prepare(job)
    game = game117.Reader(rows)
and close the reader after use. No seek, conversion or alternate decoder here.
Only three reviewed frames anchor the cuts. Other cue markers follow native
PTS on the same run, without inventing additional observed boundaries.
"""
from pathlib import Path

import bind117 as binding
from revised_game import Reader, STEP, _read
from scene_windows import digest, require
from series import D, P, sha


PLAN = '4c240991fab1c7d6fa0b985243f82559d0feb2adcdae8150f0ff681a7a707c0e'
READER = 'c66bfbe60f4021d3c24890d3ff70776316e7182f8380607939954c5acd99e6b0'
BINDER = '26670f46cd3afc7f9851e988c2bfe209f848da09b47e37fe281c697939d436f1'
CLIP = 'eej5sBg9_fQ'
TARGETS = {'G1':('G1',2,29143), 'G2':('G2',29,36637), 'G3':('G3c',70,23394)}
SOURCE = D/'game'/CLIP/'game.mp4'


def _records(plan):
    """Validate the hash-pinned study, archive-to-catalog receipt and local probe."""
    require(sha(P/'revised_game.py')==READER and sha(P/'bind117.py')==BINDER
            and binding.TARGETS==TARGETS and STEP==256, 'Changed game reader or binding')
    require(plan['n']==117 and plan['status']=='locked' and plan['scriptLocked']
            and plan['clip']==CLIP and plan['localReviewOnly'] and not plan['sourceAudio']
            and not plan['publicUseConfirmed'], 'Wrong lesson or scope')
    pins = plan['gameEvidence']
    note = _read(binding.STUDY,pins['study'])
    copy = _read(binding.RECEIPT,pins['receipt'])
    log = _read(binding.local(binding.FIELD/'frames.json',D),pins['frames'])
    origin = plan['gameSource']
    ev = _read(binding.local(SOURCE.with_name('evidence.json'),D),origin['evidenceSha'])
    stream, = ev['probe']['streams']
    require(note['n']==copy['n']==log['n']==117 and note['clip']==log['clip']==copy['clip']==ev['id']==CLIP
            and note['proof']==copy['proof']==pins['frames'] and copy['samples']==pins['study']
            and log['source']==note['source']==ev['sha256']==origin['videoRecordSha']
            and origin['evidenceSha']==log['evidence'] and ev['name']==SOURCE.name
            and copy['files']=={'game.mp4':log['source'],'evidence.json':log['evidence']}
            and Path(note['log'])==binding.FIELD/'frames.json'
            and Path(copy['source'])/'game.mp4'==Path(origin['archive'])==Path(log['sourcePath'])
            and Path(copy['target'])/'game.mp4'==Path(origin['file'])==SOURCE
            and copy['bytes']==log['sourceBytes']==binding.SIZE
            and copy['driver']==sha(P/'local_sources117.py'), 'Wrong catalog copy')
    require(all(x['localReviewOnly'] and not x['publicUseConfirmed'] for x in (ev,note,copy,log,origin))
            and all(x['silentVideoOnly'] for x in (ev,copy,origin))
            and plan['gameSource']['url']!=plan['reference']['url']
            and not log['sourceAudio'] and not note['sourceAudio']
            and (stream['codec_type'],stream['width'],stream['height'],stream['avg_frame_rate'])
                ==('video',1920,1080,'60/1')
            and log['credit']==note['credit']=={k:ev[k] for k in ('title','url','author','license')},
            'Expected local silent FHD and recorded credits')
    clock = log['clock']
    require(log['decoded'] and log['sourceRehashed'] and not clock['repeatedPts']
            and clock['timeBase']==[1,15360] and clock['firstPts']==clock['streamStartPts']==0
            and clock['intervals']==[[STEP,clock['packetCount']-1]]
            and not any(log['cadenceExceptions'].values()) and digest(log['shots'])==log['shotsSha']
            and log['driver']==sha(P/'revision_windows117.py') and log['method']==sha(P/'scene_windows.py'),
            'Changed game clock or observations')
    # The archive also includes centred and intermediate G3 crops of the
    # same full frames. Only the later sampled preference authorizes G3c.
    binding.windows.compare(log['shots'])
    draft = _read(binding.states.DRAFT,plan['story'])
    require(plan['gameShots']==binding.games(draft,note,log)
            and plan['gameShots']['G3']['pointerFrames']==[23394,23585], 'Changed inspected cuts')
    return log


def _word(c,phrase):
    hit = c['anchorFrame']
    require(type(hit) is int and c['start']<=hit<c['start']+c['count'], 'Word outside cue')
    # The clock owns blind recognition and listening. When it supplies the
    # underlying whole-word record, reject a shifted frame or split word.
    if 'changes' in c:
        m = c['changes']
        a,b = m['start48'],m['end48']
        require(m['phrase']==phrase and type(a) is type(b) is int
                and c['start48']<=a<b<=c['end48'] and c['captionStart']<=hit<c['captionEnd']
                and (a+799)//800==m['frame']==hit<(b+799)//800
                and c['firstWord']<=m['firstWord']<m['afterWord']<=c['afterWord']
                and len(m['words'])==m['afterWord']-m['firstWord']
                and phrase.replace(' ','') in ''.join(m['words']), 'Changed word marker')
    return hit


def index(job,plan,log):
    """Map every authorized (shot, observed PTS) to the full RGB and square RGB digests."""
    slots = plan['gameShots']
    require(set(slots)==set(TARGETS) and len(job['cues'])==len(plan['lines'])==71,
            'Missing shot or cue')
    rows,last,seen = {},{},set()
    cursor = 0
    for c,line,word in zip(job['cues'],plan['lines'],plan['wordCandidates'],strict=True):
        name,i,count = c['shot'],c['id'],c['count']
        require(type(i) is int and i==line['id']==word['id'] and name==line['shot']==word['shot']
                and type(c['start']) is int and c['start']==cursor and type(count) is int and count>0,
                'Cue or frame order changed')
        cursor += count
        if name not in TARGETS:
            require(name.startswith('D') and not {'sourcePts','sourceFrame','sourceSha'} & c.keys(),
                    'Game data on a demo cue')
            continue
        tag,observed_id,observed = TARGETS[name]
        slot = slots[name]
        raw = log['shots'][tag]
        cut, = slot['cuts']
        anchor, = slot['anchors']
        left,right = cut['sourceFrames']
        x = 260 if name=='G3' else 420
        require(slot['clip']==c.get('clip',CLIP)==CLIP and i in slot['cues']==raw['cues']
                and anchor['id']==observed_id and anchor['sourceFrame']==observed
                and anchor['sourcePts']==observed*STEP and observed-left in raw['detailIndices']
                and cut['window']==c.get('window',tag)==tag and raw['shot']==name
                and cut['sourceFrames']==[raw['firstFrame'],raw['endExclusive']]
                and cut['pts']==raw['pts'] and c['viewport']==cut['viewport']==raw['viewport']==[x,0,1080,1080]
                and c['sourceSha']==slot['sha256']==log['source'] and c['sourceAudio'] is False
                and not slot['sourceAudio'] and not slot['publicApproval'], 'Unapproved cut, view or anchor')
        pts = c['sourcePts']
        hit = _word(c,word['phrase'])
        require(isinstance(pts,list) and len(pts)==count and all(type(p) is int for p in pts)
                and type(c['sourceFrame']) is int and pts[hit-c['start']]==c['sourceFrame']*STEP,
                'Wrong number of frames or word position')
        if i==observed_id:
            require(name not in seen and c['sourceFrame']==observed and word['phrase']==anchor['spokenKo'],
                    'Missed reviewed event')
            seen.add(name)
        for j,p in enumerate(pts):
            source = p//STEP
            k = source-left
            require(left<=source<right and p==raw['pts'][k]==source*STEP
                    and (name not in last or p==last[name]+STEP), 'Outside cut, gap, or repeated game frame')
            last[name] = p
            rows[name,p] = dict(frame=c['start']+j,id=i,clip=CLIP,viewport=(x,0,x+1080,1080),
                                sourceIndex=k,full=raw['fullFrameHashes'][k],crop=raw['pixels'][k])
    require(seen==set(TARGETS) and cursor==job['frames'] and len(rows)==job['gameFrames']
            and job.get('engineFrames',cursor-len(rows))==cursor-len(rows), 'Incomplete footage coverage')
    return rows


def prepare(job):
    """Inside the existing guard only. Rehash the one local movie once, after all metadata checks."""
    require(type(job['n']) is int and job['n']==117 and job['plan']==PLAN and job['fps']==60
            and job['sourceAudio'] is False and job['localReviewOnly'] is True,
            'Wrong locked plan or source policy')
    plan = _read(binding.PLAN,PLAN)
    log = _records(plan)
    rows = index(job,plan,log)
    require(sha(binding.local(SOURCE,D))==log['source'],'Changed local game source')
    return rows
