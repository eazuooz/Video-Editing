"""Local skribbl.io footage. No game audio or acquisition.

Use _records(plan) and index(job, plan, log) for a metadata preflight.
Inside the existing media reservation, Reader(prepare(job)) yields verified
1080² tiles, one per native 1001/60000 s frame. Close readers after use.
For a separate cover on the same verified source use
    row = cover_row(plan, log)
    still = Reader({('G1', row['pts']): row})
The independent still never contributes a frame to the edited movie.
"""
from fractions import Fraction
from hashlib import sha256
from pathlib import Path

from PIL import Image

import bind118 as binding
import compose118 as layout
import revised_game
from revised_game import _read
from scene_windows import digest, require, stream
from series import D, P, sha


PLAN = '493fb1f7217a0b6979fc526aed7bc15ed3598964bf0ee61f93f744896aa52785'
SOURCES = {
    'bind118.py':'6f13c6e73048f7fcb9568e9d10cd055733fc50906b1974c67bfd7557f0cf57ee',
    'compose118.py':'199d6f4178738361823af76f0acfffecd7288c3efd6adb8b24d5ccd0ef4ef824',
    'revised_game.py':'c66bfbe60f4021d3c24890d3ff70776316e7182f8380607939954c5acd99e6b0',
}
CLIP = '5p5nyeQ-l2I'
SOURCE = D/'game'/CLIP/'game.mp4'
RECEIPT = binding.Q/'local-source-271ca5845c3b0406.json'
COPY = '38cb9f3e153178a5a177f9c5357dbaad59b3af37ca65670e6b5f63a6829580cd'
SHOTS = '59b8d6834bcc518d78a727130ac51454533f3cf1cb37d9e72e34c13debd72b9f'
BASE = Fraction(1,60000)
STEP = 1001
TARGETS = {'G1':('G1b',1,12772), 'G2':('G2b',29,3753), 'G3':('G3b',66,12402)}
COVER = 12984


def _records(plan):
    """Reproduce the three crop choices and the local copy chain from text only."""
    require(all(sha(P/k)==v for k,v in SOURCES.items()) and binding.signature(plan)==layout.PLAN==PLAN
            and plan['n']==118 and plan['status']=='locked' and plan['scriptLocked']
            and plan['clip']==CLIP and plan['localReviewOnly'] and not plan['sourceAudio']
            and not plan['publicUseConfirmed'], 'Changed source or locked lesson')
    review, log, _, _ = binding.observation()
    copy = _read(binding.local(RECEIPT,D),COPY)
    source = _read(binding.local(SOURCE.with_name('evidence.json'),D),plan['evidence'])
    probe, = source['probe']['streams']
    require(copy['n']==118 and copy['clip']==source['id']==CLIP and source['name']==SOURCE.name
            and copy['proof']==review['proof']==plan['sourceProof']
            and copy['samples']==binding.FIELD_SHA==plan['gameStudy']
            and copy['driver']==sha(P/'local_sources117.py')
            and Path(copy['source'])==binding.ARCHIVE and Path(copy['target'])==SOURCE.parent
            and copy['files']=={'game.mp4':log['source'],'evidence.json':log['evidence']}
            and copy['bytes']==log['sourceBytes'] and log['evidence']==plan['evidence']
            and source['sha256']==log['source'] and log['credit']=={k:source[k] for k in
                ('title','url','author','license')} and source['url']!=plan['reference']['url'],
            'Different footage, study or provenance')
    require(all(x['localReviewOnly'] and x['silentVideoOnly'] and not x['publicUseConfirmed']
                for x in (source,copy))
            and (probe['codec_type'],probe['codec_name'],probe['width'],probe['height'],probe['avg_frame_rate'])
                ==('video','h264',1920,1080,'60000/1001'), 'Use the reviewed silent FHD source only')
    clock = log['clock']
    require(not any(log['cadenceExceptions'].values()) and not clock['repeatedPts']
            and clock['firstPts']==clock['streamStartPts']==0 and clock['timeBase']==[1,60000]
            and clock['intervals']==[[STEP,clock['packetCount']-1]]
            and plan['gameShots']==binding.games(plan,review,log)
            and plan['coverCandidate']==binding.cover(review,log), 'Different cadence, crops or cover')
    return log


def _row(log, name, pts, frame, cue):
    tag = TARGETS[name][0]
    raw = log['shots'][tag]
    number = pts//STEP
    i = number-raw['firstFrame']
    x = 480 if name=='G2' else 500
    require(raw['shot']==name and raw['viewport']==[x,232,778,778]
            and raw['firstFrame']<=number<raw['endExclusive'] and raw['pts'][i]==pts==number*STEP,
            'Not a sampled tight window')
    return dict(frame=frame,id=cue,shot=name,clip=CLIP,window=tag,scale='1/60000',pts=pts,
                sourceFrame=number,sourceIndex=i,viewport=(x,232,x+778,1010),
                full=raw['fullFrameHashes'][i],crop=raw['pixels'][i])


def cover_row(plan,log):
    """Tight G1b only. The wider archival cover crop discloses the answer."""
    still = plan['coverCandidate']
    require(binding.signature(plan)==PLAN and still['frame']==COVER and still['pts']==COVER*STEP
            and not still['useWideCover'] and still['shot']=='G1b'
            and still['viewport']==[500,232,778,778], 'Wrong cover time or crop')
    row = _row(log,'G1',COVER*STEP,None,None)
    require(digest(log['shots'])==log['shotsSha']==SHOTS and row['crop']==still['rgbSha'] and log['shots']['cover']['targetPts']==row['pts']
            and row['full']==log['shots']['G1']['fullFrameHashes'][row['sourceIndex']],
            'Different cover pixels')
    return row


def index(job,plan,log):
    """Bind all requested frames. Keep native repeats at distinct PTS."""
    # The compositor validates whole words, both overlay changes, 67 exact cues,
    # contiguous source PTS across cue cuts, and the closed ring at frame 12801.
    require(layout._validate(job)==plan and layout.PLAN==PLAN and set(plan['gameShots'])==set(TARGETS)
            and digest(log['shots'])==log['shotsSha']==SHOTS and log['source']==plan['gameShots']['G1']['sha256'],
            'Different locked timeline or source')
    rows = {}
    for c in job['cues']:
        name = c['shot']
        if name not in TARGETS:
            require(not {'sourcePts','sourceFrame','sourceSha'} & c.keys(), 'Game data on desk shot')
            continue
        tag,anchor,observed = TARGETS[name]
        raw = log['shots'][tag]
        track = c['sourcePts']
        hit = track[c['anchorFrame']-c['start']]
        require(c.get('clip',CLIP)==CLIP and c.get('window',tag)==tag and c.get('sourceAudio') is False
                and c.get('sourceSha')==log['source'] and c.get('viewport')==raw['viewport']
                and type(c.get('sourceFrame')) is int and c['sourceFrame']*STEP==hit,
                'Missing crop, word position or muted source pin')
        if c['id']==anchor:
            require(hit==observed*STEP and observed-raw['firstFrame'] in raw['detailIndices'],
                    'Unobserved sample at spoken anchor')
        for j,pts in enumerate(track):
            rows[name,pts] = _row(log,name,pts,c['start']+j,c['id'])
    require(('G1',12801*STEP) in rows and len(rows)==job['gameFrames']==len({p for _,p in rows})
            and job['engineFrames']+len(rows)==job['frames'], 'Missing closed ring or incorrect game duration')
    return rows


def prepare(job):
    """Call inside the assembly reservation. Never open the archival sibling movie."""
    plan = _read(binding.PLAN,PLAN)
    log = _records(plan)
    rows = index(job,plan,log)
    require(sha(binding.local(SOURCE,D))==log['source'], 'Changed local game source')
    return rows


def frames(first):
    import av
    with av.open(str(binding.local(SOURCE,D))) as media:
        video = stream(media)
        require(video.time_base==BASE and video.average_rate==Fraction(60000,1001)
                and video.codec_context.name=='h264', 'Unexpected game stream clock')
        video.thread_count = 1
        media.seek(first,stream=video,backward=True)
        for item in media.decode(video):
            require(type(item.pts) is int and item.time_base==BASE, 'Unclocked frame')
            if item.pts>=first:
                yield item


class Reader(revised_game.Reader):
    """Stream verified RGB. Match both recorded hashes before any resizing."""

    def __call__(self,shot,pts):
        key = shot,pts
        require(type(pts) is int and key in self.rows and shot in TARGETS, 'Unplanned game frame')
        entry = self.rows[key]
        x = 480 if shot=='G2' else 500
        require(entry['pts']==pts and entry['clip']==CLIP and entry['window']==shot+'b'
                and entry['viewport']==(x,232,x+778,1010), 'Unapproved viewport')
        if self.last==key:
            return self.cached.copy()
        if self.last!=(shot,pts-STEP):
            self.close()
            self.cursor = frames(pts)
        try:
            item = next(self.cursor,None)
            require(item is not None and item.pts==pts, 'Missing or shifted frame')
            rgb = item.to_image()
            require(rgb.mode=='RGB' and rgb.size==(1920,1080)
                    and sha256(rgb.tobytes()).hexdigest()==entry['full'], 'Changed game pixels')
            crop = rgb.crop(entry['viewport'])
            require(crop.size==(778,778) and sha256(crop.tobytes()).hexdigest()==entry['crop'],
                    'Changed game crop')
            self.cached = crop.resize((1080,1080),Image.Resampling.LANCZOS)
        except Exception:
            self.close()
            raise
        self.last = key
        if entry['frame'] is not None:
            self.seen.add(entry['frame'])
        return self.cached.copy()
