"""Read the inspected CS2 frames and Unity captures for episode 130, without sound."""
from hashlib import sha256
from io import BytesIO
from PIL import Image

import corners130 as field
import frames130
from series import P, Q, D, read, sha

require = field.require
MEDIA = field.SOURCE/'game-avc-299.mp4'
LOG = Q/'130/corners-f4fe2d5059fd2ce6/frames.json'
REVIEW = P/'trials/130-visual-review.json'
SOURCE = '8ed8ef1888f0e6732230fdde002e9e96cca9e6e1392cb47cf90329a83da2eb64'
EVIDENCE = '54d0d869a5bc91473a5baf9c029ac8a9b386dc6661c2ce0d1acb79dd6108597f'
INSPECTED = 'b88e843a75cbab00bf599687ff1c2207f3e46641688e068e8f7992b36eb5bd8f'


def index(job, slots, shots):
    """Cross-check the sample clock against both the footage log and the narrative."""
    rows = {}
    cuts = [s for s in job['shots'] if s['shot'].startswith('G')]
    require([s['shot'] for s in cuts]==['G1','G2','G3'], 'Missing CS2 cut')
    for shot in cuts:
        name = shot['shot']
        slot = slots[name]
        window = shot['window']
        record = shots[window]
        i, j = shot['sourceFirst'], shot['sourceStop']
        left, right = slot['frameInspection']
        anchor = slot['anchor']
        require(window==slot['window']==record['shot'] and not shot['sourceAudio']
                and shot['viewport']==record['viewport']==[420,0,1080,1080]
                and shot['clip']==field.CLIP and shot['sourceSha']==SOURCE
                and slot['span'][0]<=i<=left<=anchor<right<=j<=slot['span'][1]
                and shot['count']==j-i and shot['anchorFrame']==shot['start']+anchor-i,
                'Game event missing or off-clock')
        cues = [c for c in job['cues'] if c['shot']==name]
        require([c['id'] for c in cues]==slot['cues'] and cues[0]['start']==shot['start']
                and cues[0]['captionStart']<=shot['anchorFrame']<cues[-1]['captionEnd'],
                'Missing game question or answer')
        for cue in cues:
            require(cue['window']==window and cue['scale']=='1/15360' and not cue['sourceAudio']
                    and len(cue['sourcePts'])==cue['count'], 'Wrong cue')
            for offset, pts in enumerate(cue['sourcePts']):
                frame = cue['start']+offset
                k = i+frame-shot['start']
                require(i<=k<j and pts==record['pts'][k]==record['startPts']+256*k
                        and (window,k,pts) not in rows, 'Duplicated or shifted frame')
                rows[window,k,pts] = dict(frame=frame, id=cue['id'], sourceIndex=k, sourcePts=pts,
                    window=window, full=record['fullFrameHashes'][k], crop=record['pixels'][k])
    require(len(rows)==job['gameFrames']==sum(s['count'] for s in cuts)
            ==len({a[2] for a in rows})==len({r['frame'] for r in rows.values()}), 'Coverage')
    return rows


def prepare(job):
    evidence = field.SOURCE/'evidence.json'
    require(sha(evidence)==EVIDENCE and sha(REVIEW)==INSPECTED and
            sha(frames130.PLAN)==job['plan']==frames130.PIN,'Wrong local source')
    rec, study = read(evidence),read(REVIEW)
    require(sha(LOG)==study['frames'] and not study['holds'] and study['localReviewOnly']
            and not study['publicUseConfirmed'] and rec['id']==field.CLIP and rec['muted']
            and rec['localReviewOnly'] and not rec['publicUseConfirmed'], 'Scope or rights changed')
    log = read(LOG)
    slots = read(frames130.PLAN)['sourceSlots']
    require(slots==study['slots'] and not log['sourceAudio'] and log['decoded']
            and log['shotsSha']==field.field.digest(log['shots'])
            and log['method']==field.METHOD==sha(P/'scene_windows.py')
            and log['driver']==sha(P/'corners130.py') and
            log['source']==rec['sha256']==SOURCE and
            MEDIA.resolve(strict=True)==D.resolve()/'game'/field.CLIP/MEDIA.name and
            sha(MEDIA)==SOURCE,'Changed CS2 footage or log')
    return index(job,slots,log['shots'])


def unity(i, expected):
    path = frames130.CAPTURE/f'{i:05}.png'
    data = path.read_bytes()
    require(sha256(data).hexdigest()==expected, 'Native image changed')
    with Image.open(BytesIO(data)) as im:
        require(im.size==(1080,1080) and im.format=='PNG','Pilot resolution')
        return im.convert('RGB')


def frames(first):
    import av
    with av.open(str(MEDIA)) as media:
        video = field.field.stream(media)
        require(video.time_base==field.BASE and video.average_rate==60, 'CS2 time base')
        video.thread_count=1
        media.seek(first,stream=video,backward=True)
        for item in media.decode(video):
            require(type(item.pts) is int and item.time_base==field.BASE,'Unclocked frame')
            if item.pts>=first:
                yield item


class Reader:
    def __init__(self,rows):
        self.rows = rows
        self.cursor = None
        self.last = -1
        self.seen = set()

    def close(self):
        if self.cursor is not None:
            self.cursor.close()
            self.cursor = None

    def __call__(self, window, i, pts):
        entry = self.rows[window,i,pts]
        if self.cursor is None or not self.last<pts<=self.last+15360:
            self.close()
            self.cursor = frames(pts)
        for item in self.cursor:
            if item.pts<pts:
                continue
            require(item.pts==pts,'Frame skipped')
            rgb = item.to_image()
            require(rgb.size==(1920,1080) and rgb.mode=='RGB'
                    and sha256(rgb.tobytes()).hexdigest()==entry['full'], 'Changed game frame')
            crop = rgb.crop((420,0,1500,1080))
            require(sha256(crop.tobytes()).hexdigest()==entry['crop'], 'Changed crop')
            self.last = pts
            self.seen.add(entry['frame'])
            return crop
        raise ValueError('Missing game frame')
