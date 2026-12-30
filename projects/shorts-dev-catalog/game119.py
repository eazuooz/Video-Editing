"""TABS #119, approved silent crop windows and an independent G2 cover.

_records, attach_game, index and cover_row use metadata only. Within the
production reservation call Reader(prepare(job)), closing it after playback.
The G3 source index refers to scout 323's full trace, never the rejected
first-contact scene. Its 154-frame limit includes the entire voiced cut.
"""
from fractions import Fraction
from hashlib import sha256
from pathlib import Path

from PIL import Image

import bind119 as binding
import revised_game
from revised_game import _read
from scene_windows import digest, require, stream
from series import D, P, sha
from speech_review import clean


PLAN = '55b0d3519adb60ebac2c56adc7e6147d0b4d4c30c75fef621ba1d5ab839cec43'
SOURCES = {
    **binding.METHODS,
    'bind119.py':'622fe42e71002abdf6cb06cdb124866b4cffbaadcb9764a159c1f7cbf7af35d5',
    'revised_game.py':'c66bfbe60f4021d3c24890d3ff70776316e7182f8380607939954c5acd99e6b0',
    'speech_review.py':'487965abb4764a6f16b1d6ffd255636fb071288cc334aea659018f3da4ce284a',
    'trials/119-revision-field-v1.json':binding.FIELD_PIN,
    'trials/119-landing-selection-v1.json':binding.END_PIN,
}
CLIP = 'ColqWCqbJhs'
SOURCE = D/'game'/CLIP/'game.mp4'
RECEIPT, COPY = binding.RECEIPT,binding.COPY_PIN
# Digest of the selected G1, G2, cover and replacement G3 data only.
SHOTS = '955822da24b24ac46926497c59080eb8cd715711f2a7d7a05e618add0ae349ec'
BASE = Fraction(1,60000)
STEP = 1001
TARGETS = {'G1':('쓰러질',2,18197),'G2':('몽둥이가',43,8650),'G3':('다리',67,19012)}
# First and exclusive end frames, left edge and square side. y = 0 throughout.
BOUNDS = {'G1':(18102,18454,605,984),'G2':(8512,8818,585,984),'G3':(18968,19122,540,900)}
COVER = 8662
POINTER_OFF = 8733


def _records(plan):
    """Reconstruct both original records and reject stale, mixed or reused evidence."""
    require(__debug__ and all(sha(binding.local(P/k,P))==v for k,v in SOURCES.items())
            and binding.signature(plan)==PLAN and plan['n']==119 and plan['code']=='B73'
            and plan['clip']==CLIP and plan['status']=='locked' and plan['scriptLocked']
            and plan['localReviewOnly'] and not plan['sourceAudio'] and not plan['publicUseConfirmed'],
            'Changed lesson, game, or production tools')
    draft = _read(binding.prep.LESSON,binding.DRAFT)
    note,ending,logs = binding.observation(draft)
    log = logs[binding.FIELD][0]
    selected, = [s for s in ending['studies'] if s['scout']==323]
    extra = logs[(D/selected['proof']).parent][0]
    copy = _read(binding.local(RECEIPT,D),COPY)
    src = plan['gameSource']
    ev = _read(binding.local(SOURCE.with_name('evidence.json'),D),src['evidenceSha'])
    probe, = ev['probe']['streams']
    require(copy['n']==log['n']==extra['n']==119 and copy['clip']==ev['id']==src['id']==CLIP
            and Path(src['file'])==SOURCE and Path(src['archive'])==binding.ARCHIVE/'game.mp4'
            and copy['files']=={'game.mp4':src['videoRecordSha'],'evidence.json':src['evidenceSha']}
            and src['videoRecordSha']==ev['sha256']==log['source']==extra['source']
            and src['evidenceSha']==log['evidence']==extra['evidence']
            and src['channel']==ev['channel'] and src['licenseRecord']==ev['license']
            and all(src[k]==ev[k] for k in ('author','title','url'))
            and ev['url']!=plan['reference']['url']
            and log['credit']==extra['credit']=={k:ev[k] for k in ('author','title','url','license')}
            and all(v['localReviewOnly'] and not v['publicUseConfirmed'] for v in (ev,src,copy,log,extra))
            and all(v['silentVideoOnly'] for v in (ev,src,copy))
            and (probe['codec_type'],probe['codec_name'],probe['width'],probe['height'],probe['avg_frame_rate'])
                ==('video','h264',1920,1080,'60000/1001'), 'Changed FHD source, scope or credits')
    clock = log['clock']
    g = plan['gameShots']
    require(not clock['repeatedPts'] and clock['firstPts']==clock['streamStartPts']==0
            and clock['timeBase']==[1,60000] and clock['intervals']==[[STEP,clock['packetCount']-1]]
            and plan['gameEvidence']==dict(study=binding.FIELD_PIN,frames=note['proof'],receipt=COPY,
                                            ending=binding.END_PIN)
            and plan['lines']==binding.reviewed_lines(draft,ending)
            and g==binding.games(dict(draft,lines=plan['lines']),note,ending,logs)
            and plan['coverCandidate']==note['coverCandidate'] and g['G2']['pointerOffByFrame']==POINTER_OFF
            and g['G3']['proof']==selected['sha256'] and not any(g['G3'][k] for k in
                ('firstContactVisible','trackSingleSoldier','pointers')), 'Changed game timing or last cut')
    shots = {k:log['shots'][k] for k in ('G1','G2','cover')}
    shots['G3'] = extra['shots']['G3']
    require(digest(shots)==SHOTS,'Mismatched crop or scene')
    return dict(shots=shots,source=log['source'],evidence=log['evidence'],credit=log['credit'])


def _word(c):
    m = c.get('changes')
    hit = c['anchorFrame']
    require(isinstance(m,dict) and type(hit) is type(m['start48']) is type(m['end48']) is int
            and c['start48']<=m['start48']<m['end48']<=c['end48']
            and c['start']<=c['captionStart']==(c['start48']+799)//800<=hit
            and hit==(m['start48']+799)//800==m['frame']<(m['end48']+799)//800
            <=c['captionEnd']==(c['end48']+799)//800<=c['start']+c['count']
            and c['firstWord']<=m['firstWord']<m['afterWord']<=c['afterWord']
            and len(m['words'])==m['afterWord']-m['firstWord'] and clean(m['phrase'])
            and clean(m['phrase']) in clean(''.join(m['words'])) and clean(m['phrase']) in clean(c['ko']),
            'Game marker must use a whole word in this cue')
    return hit


def _tracks(group,record):
    """Align exactly one observed event per shot and walk the unbroken native PTS."""
    name = group[0]['shot']
    word,ident,observed = TARGETS[name]
    lo,hi,x,side = BOUNDS[name]
    cut, = record['cuts']
    anchor, = record['anchors']
    require([c['id'] for c in group]==record['cues'] and cut['window']==name
            and cut['sourceFrames']==[lo,hi] and cut['viewport']==[x,0,side,side]
            and anchor['id']==ident and anchor['sourceFrame']==observed and anchor['spokenKo']==word,
            'Changed observed anchor or crop')
    focus, = [c for c in group if c['id']==ident]
    offset = observed-_word(focus)
    first = group[0]['start']
    require(focus['changes']['phrase']==word and lo<=offset+first, f'{name} starts before reviewed footage')
    output = []
    for c in group:
        begin = offset+c['start']
        stop = begin+c['count']
        require(c['shot']==name and first==c['start'] and lo<=begin<stop<=hi,
                f'{name} is not a contiguous fit in the approved window')
        output.append(dict(sourcePts=cut['pts'][begin-lo:stop-lo],sourceFrame=offset+_word(c),
                           sourceSha=record['sha256'],viewport=list(cut['viewport']),sourceAudio=False,
                           clip=CLIP,window=name))
        first += c['count']
    return output


def attach_game(group,record):
    """Clock helper. Do not rewrite a partly mapped, overlong or shifted shot."""
    plan = _read(binding.PLAN,PLAN)
    require(group and group[0]['shot'] in TARGETS and record==plan['gameShots'][group[0]['shot']],
            'Use only locked game windows')
    rows = _tracks(group,record)
    require(all(not (x.keys() & c.keys()) for x,c in zip(rows,group,strict=True)), 'Already mapped')
    for c,values in zip(group,rows,strict=True):
        c.update(values)


def _check(plan,log):
    require(binding.signature(plan)==PLAN and digest(log['shots'])==SHOTS
            and log['source']==plan['gameSource']['videoRecordSha']
            and log['evidence']==plan['gameSource']['evidenceSha']
            and log['credit']==plan['gameShots']['G3']['credit'],'Changed study or plan')


def _row(log,name,pts,frame,cue):
    raw = log['shots'][name]
    lo,hi,x,w = BOUNDS[name]
    number = pts//STEP
    i = number-raw['firstFrame']
    require(type(pts) is int and lo<=number<hi and raw['shot']==name
            and raw['viewport']==[x,0,w,w] and raw['pts'][i]==pts==number*STEP,
            'Unobserved crop or packet time')
    return dict(frame=frame,id=cue,shot=name,clip=CLIP,window=name,scale='1/60000',pts=pts,
                sourceFrame=number,sourceIndex=i,viewport=(x,0,x+w,w),
                full=raw['fullFrameHashes'][i],crop=raw['pixels'][i],
                pointerForbidden=name=='G3' or (name=='G2' and number>=POINTER_OFF))


def cover_row(plan,log):
    """Use the reviewed game pixels. The final layout must check lower HUD visibility."""
    _check(plan,log)
    c = plan['coverCandidate']
    row = _row(log,'G2',COVER*STEP,None,None)
    raw = log['shots']['cover']
    i = COVER-raw['firstFrame']
    require(c['shot']==raw['shot']=='G2' and c['useWideCover'] and c['frame']==raw['targetFrame']==COVER
            and c['pts']==raw['targetPts']==raw['pts'][i]==row['pts'] and i in raw['detailIndices']
            and c['viewport']==raw['viewport']==[585,0,984,984]
            and c['rgbSha']==row['crop']==raw['pixels'][i] and row['full']==raw['fullFrameHashes'][i],
            'Mismatch between the independent cover and G2')
    return row


def index(job,plan,log):
    """Verify 67 cue positions, three game runs and both pixel hashes for each selection."""
    _check(plan,log)
    gate = job['gate']
    require(job['n']==119 and job['plan']==PLAN and job['fps']==60 and job.get('rate',48000)==48000
            and job['frames']==(job['samples48']+799)//800 and job['sourceAudio'] is False
            and job['localReviewOnly'] is True and gate['n']==119 and gate['plan']==PLAN
            and gate['acceptedRaw'] is gate['listened'] is True and gate['holds']==[]
            and gate['reviewed']==list(range(1,68)) and len(job['cues'])==67,'Wrong local edit or voice gate')
    groups = {k:[] for k in TARGETS}
    cursor = 0
    for c,line in zip(job['cues'],plan['lines'],strict=True):
        name = c['shot']
        require(all(c[k]==v for k,v in line.items()) and type(c['start']) is type(c['count']) is int
                and c['start']==cursor and c['count']>0,'Changed cue or order')
        cursor += c['count']
        if name in groups:
            groups[name].append(c)
        else:
            require(not {'sourceFrame','sourcePts','sourceSha'} & c.keys(),'Game substituted for a demo')
    rows = {}
    for name,group in groups.items():
        tracks = _tracks(group,plan['gameShots'][name])
        for c,wanted in zip(group,tracks,strict=True):
            require(c.get('sourceAudio') is False and type(c.get('sourceFrame')) is int and
                    all(c.get(k)==v for k,v in wanted.items()),'Changed game crop, source or word timing')
            for j,p in enumerate(c['sourcePts']):
                rows[name,p] = _row(log,name,p,c['start']+j,c['id'])
    require(cursor==job['frames'] and job['gameFrames']==len(rows)==len({p for _,p in rows})
            and len(rows)+job['engineFrames']==cursor,'Incomplete, overlapping or truncated edits')
    return rows


def prepare(job):
    """For use inside the assembly guard only. Never decode the sibling file."""
    plan = _read(binding.PLAN,PLAN)
    log = _records(plan)
    rows = index(job,plan,log)
    require(sha(binding.local(SOURCE,D))==log['source'],'Changed game source')
    return rows


def frames(first):
    import av
    with av.open(str(binding.local(SOURCE,D))) as media:
        video = stream(media)
        require(video.time_base==BASE and video.average_rate==Fraction(60000,1001)
                and video.codec_context.name=='h264','Unexpected native stream')
        video.thread_count = 1
        media.seek(first,stream=video,backward=True)
        for item in media.decode(video):
            require(type(item.pts) is int and item.time_base==BASE,'Missing game time base')
            if item.pts>=first:
                yield item


class Reader(revised_game.Reader):
    """One sequential decoder. Verify both native hashes before enlarging for the panel."""
    def __call__(self,shot,pts):
        key = shot,pts
        require(type(pts) is int and key in self.rows and shot in TARGETS,'Unplanned game frame')
        entry = self.rows[key]
        lo,hi,x,w = BOUNDS[shot]
        require(entry['shot']==entry['window']==shot and entry['clip']==CLIP and entry['pts']==pts
                and entry['viewport']==(x,0,x+w,w) and pts==entry['sourceFrame']*STEP
                and lo<=entry['sourceFrame']<hi,'Unapproved crop or source position')
        if self.last==key:
            return self.cached.copy()
        if self.last!=(shot,pts-STEP):
            self.close()
            self.cursor = frames(pts)
        try:
            item = next(self.cursor,None)
            require(item is not None and item.pts==pts,'Shifted game decoder')
            rgb = item.to_image()
            require(rgb.mode=='RGB' and rgb.size==(1920,1080)
                    and sha256(rgb.tobytes()).hexdigest()==entry['full'],'Changed game pixels')
            crop = rgb.crop(entry['viewport'])
            require(crop.size==(w,w) and sha256(crop.tobytes()).hexdigest()==entry['crop'],'Changed crop')
            self.cached = crop.resize((1080,1080),Image.Resampling.LANCZOS)
        except Exception:
            self.close()
            raise
        self.last = key
        if entry['frame'] is not None:
            self.seen.add(entry['frame'])
        return self.cached.copy()
