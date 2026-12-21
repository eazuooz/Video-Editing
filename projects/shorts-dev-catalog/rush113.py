"""Stream the three signed water observations from the existing silent recording."""
from fractions import Fraction
from hashlib import sha256
from pathlib import Path

from PIL import Image

import clock113 as clock
import scene_windows as field
import tide113 as tide
from series import P, read, sha

require=clock.require
OBS=clock.source.REVIEW
LOG=clock.source.FIELD/'frames.json'
SOURCE=tide.SOURCE/'game-avc-299.mp4'
MEDIA='467ea451606c3fb3ffd40593c54af79b76b100f0adc0afd913afd0a93aebd66c'
EVIDENCE='9fa7f6674b6f1a2e9a8a693c27c7ffc0d4f5dbe5c72c81ccf75e22e3f5133b0b'
TIME_BASE=Fraction(1,15360)
DIVE=4904704


def index(job,study,log):
    rows=[]
    for c in job['cues']:
        name=c['shot']
        if name not in clock.CUTS:
            require('sourcePts' not in c and 'views' in c,'Unexpected slot')
            continue
        a,b,_=clock.CUTS[name]
        route=study['slots'][name]
        key=route['window']
        take=log['shots'][key]
        require(key==c['window'] and c['id'] in route['cues'] and not c['sourceAudio']
                and c['scale']=='1/15360' and len(c['sourcePts'])==c['count']
                and route['span'][0]<=a<b<=route['span'][1],'Off plan')
        for j,p in enumerate(c['sourcePts']):
            i=a+c['sourceOffset']+j
            require(a<=i<b and p==take['pts'][i],'Off source clock')
            rows.append(dict(id=c['id'],frame=c['start']+j,shot=name,sourceIndex=i,sourcePts=p,
                viewport=take['viewport'],full=take['fullFrameHashes'][i],crop=take['pixels'][i]))
    require(len(rows)==job['gameFrames']==len({r['frame']for r in rows})==569 and
            len({r['sourcePts']for r in rows})==569 and
            [(r['shot'],r['sourceIndex'])for r in rows]==[
                (k,i)for k,(a,b,_) in clock.CUTS.items()for i in range(a,b)],'Coverage')
    require(rows[117]['id']==3 and rows[117]['sourcePts']==DIVE and rows[117]['sourceIndex']==169
            and all(y['frame']==x['frame']+1 and y['sourcePts']==x['sourcePts']+256
                    for x,y in zip(rows,rows[1:]) if x['shot']==y['shot']),'Splash or cut shifted')
    return rows


def prepare(job):
    study=clock.source.pinned(OBS,clock.source.PIN)
    log=clock.source.pinned(LOG,study['frames'])
    rec=clock.source.pinned(SOURCE.parent/'evidence.json',EVIDENCE)
    require(sha(SOURCE)==MEDIA==rec['sha256']==log['source']==study['source']
            and rec['muted'] and not rec['publicUseConfirmed'] and rec['id']==tide.CLIP
            and not log['sourceAudio'] and not study['sourceAudio'] and log['decoded']
            and log['shotsSha']==field.digest(log['shots']) and log['method']==tide.METHOD==sha(P/'scene_windows.py')
            and log['driver']==sha(P/'tide113.py') and log['survey']==study['survey'],'Other footage')
    return dict(n=113,frames=index(job,study,log),source=MEDIA,evidence=EVIDENCE,
                study=clock.source.PIN,frameLog=study['frames'],credit=study['credit'],
                fps=60,sourceAudio=False,publicUseConfirmed=False,localReviewOnly=True)


def frames(first):
    import av
    with av.open(str(SOURCE)) as media:
        video=field.stream(media)
        require(video.time_base==TIME_BASE and video.average_rate==60,'Playback rate')
        video.thread_count=1
        media.seek(first,stream=video,backward=True)
        for item in media.decode(video):
            require(type(item.pts) is int and item.time_base==TIME_BASE,'Decoder time')
            if item.pts>=first:
                yield item


def panel(rgb,row):
    x,y,w,h=row['viewport']
    require(rgb.mode=='RGB' and rgb.size==(1920,1080) and 0<=x<=840 and (y,w,h)==(0,1080,1080)
            and sha256(rgb.tobytes()).hexdigest()==row['full'],'Different source picture')
    crop=rgb.crop((x,y,x+w,y+h))
    require(sha256(crop.tobytes()).hexdigest()==row['crop'],'Different framing')
    return crop.resize((984,984),Image.Resampling.LANCZOS)


class Reader:
    """One forward decoder for a cut. A seek starts at the nearest earlier keyframe."""
    def __init__(self):
        self.cursor=None
        self.previous=-1

    def get(self,row):
        t=row['sourcePts']
        if self.cursor is None or not self.previous<t<=self.previous+15360:
            if self.cursor is not None:
                self.cursor.close()
            self.cursor=frames(t)
        for f in self.cursor:
            if f.pts<t:
                continue
            require(f.pts==t,'Missing signed frame')
            self.previous=t
            return panel(f.to_image(),row)
        raise ValueError('Recording ended early')
