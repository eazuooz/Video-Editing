"""Read the 112 survey by default. Only --inspect followed by its observation
SHA-256 may open the local silent video, and only within the resource guard.
"""
import argparse
from fractions import Fraction
from functools import partial
from pathlib import Path
import re
from types import SimpleNamespace

import run_remaining as queue
import scene_windows as field
from scene_windows import digest, require
from series import D, O, P, Q, read, reserve, sha, store

ROOT = Q/'112'
OBSERVATION = P/'trials/112-observation-v1.json'
PIN = '2e326127f474c1bf067c73aebaaa6b916a269b5e1c056f0d6b38c6286cf6fea6'
SCOUT = P/'trials/111-115-media-search-v1.json'
SEARCH = 'fd14b5a189706ec2256aa7785d9d1d9032b660e849ce1424d25418d2aba431be'
ANALYZER = '504a5f72bfdb405d8c35fbde2f962dd1bd3e3a6a391d33f966fa1138762c225c'
PROGRAMS = P/'trials/remaining98-programs.json'
PROGRAM_PIN = '8e9eaa602286fa35e74cbb046ef9c2a424b2029be2acf3f06344b16a63ce7a41'
CLIP = 'ytCulODDO9Q'
VIDEO = D/'game'/CLIP/'game.mp4'
SOURCE = 'ecd361481f2f19474a58fa2ea776ca04742fbc67bc013d756bbd02b5719d86ed'
TIME_BASE = Fraction(1,30000)
KEYS = ('G1','G2a','G2b','G3')
SIDE = 375
COLS = 4
PAGE = COLS*4


def active():
    require(112 in queue.scope_check(read(O/'status.json')) and not queue.sibling_exists(112)
            and not queue.stop.exists(), '112 out of scope, claimed by sibling, or stopped')
    field.active(112)
    require(not (P/'trials/112.json').exists() and not (ROOT/'pilot.json').exists(),
            'An approved production plan already has its own inputs')


def provenance(obs, lead, entry, evidence):
    info = lead['metadata']
    require(obs['clip']==lead['id']==entry['id']==evidence['id']==CLIP
            and obs['priorClip']!=CLIP and lead['sameGameTitle'] and not lead['alternateGame']
            and evidence['url']=='https://www.youtube.com/watch?v='+CLIP
            and info['author']=='Big Simple'
            and info['license']=='Creative Commons Attribution license (reuse allowed)'
            and not entry['approved'] and not evidence['publicUseConfirmed']
            and all(entry[k]==v for k,v in info.items())
            and all(obs['frameReview'][k]==info[k]==evidence[k]
                    for k in ('title','author','license','url')), 'Independent source credit changed')
    track, = evidence['probe']['streams']
    require(evidence['name']==VIDEO.name and evidence['sha256']==obs['source']==SOURCE
            and (track['codec_type'],track['width'],track['height'])==('video',1920,1080)
            and obs['frameReview']['audioStream'] is False,
            'Expected the pinned silent FHD source')


def requests(obs, survey, draft):
    review = obs['frameReview']
    samples = survey['times']
    require(survey['file']==SOURCE and survey['id']==CLIP and not survey['continuous']
            and survey['scale']==review['scale']=='1/30000' and len(samples)==64
            and all(a['pts']<b['pts'] for a,b in zip(samples,samples[1:]))
            and all(round(t['pts']/30000,5)==t['t'] for t in samples), 'Changed survey clock')
    cuts = {}
    for key, item, index in zip(KEYS,obs['windows'],(14,43,44,50),strict=True):
        shot = key[:2]
        proposal = review['shots'][shot]
        require(item['shot']==shot and item['note'].strip() and not proposal['confirmed']
                and not draft['gameCandidates'][shot]['confirmed']
                and proposal['cues']==[r['id'] for r in draft['lines'] if r['shot']==shot],
                'Wrong 112 game cue or confirmation')
        a,b = field.bounds(item)
        field.disjoint(a,b,cuts.values())
        x,y,w,h = item['viewport']
        require(all(type(n) is int and n%2==0 for n in (x,y,w,h))
                and x>=0 and y>=0 and w==h>=SIDE and x+w<=1920 and y+h<=1080,
                'Invalid FHD square crop')
        anchor, = [v for v in proposal['anchors'] if v['index']==index]
        require(all(anchor[k]==samples[index][k] for k in ('pts','t'))
                and a<=anchor['pts']*TIME_BASE<b, 'Survey anchor outside candidate')
        cuts[key] = dict(item,cues=proposal['cues'],confirmed=False,
                         surveyIndex=index,anchorPts=anchor['pts'])
    return cuts


def prepare():
    """Check only metadata and existing survey evidence. No video access or writes."""
    require(__debug__ and sha(OBSERVATION)==PIN and sha(SCOUT)==SEARCH
            and sha(P/'scene_windows.py')==ANALYZER and sha(PROGRAMS)==PROGRAM_PIN,
            'Recheck 112 observation, search or inspection method')
    obs, catalog = read(OBSERVATION),read(SCOUT)
    lead = catalog['newSources']['112']
    require(lead['n']==obs['n']==112 and obs['localReviewOnly'] and not obs['selected']
            and not obs['humanApproved'] and not obs['publicUseConfirmed']
            and catalog['queue']==sha(P/'queue.json') and catalog['localReviewOnly']
            and all(sha(P/k)==v for pins in (catalog['methods'],read(PROGRAMS)) for k,v in pins.items()),
            'Changed scope or shared program')
    review = obs['frameReview']
    draft = P/'drafts/112-pilot.json'
    source = Q/'leads/112'/(CLIP+'.json')
    evidence = VIDEO.with_name('evidence.json')
    survey = ROOT/review['path']
    require(sha(draft)==obs['draft']==lead['draft'] and read(draft)['clip']==obs['priorClip']
            and read(draft)['status']=='draft' and sha(P/'trials/112-lead.json')==obs['study']==lead['prior']
            and sha(P/'trials/112-reference-listening.json')==obs['reference']
            and sha(source)==lead['source']==review['lead'] and review['search']==SEARCH
            and sha(evidence)==obs['evidence'] and sha(survey)==review['survey']
            and sha(survey.with_suffix('.jpg'))==review['sheet']==read(survey)['sheet'],
            'Changed original study, episode, clip or survey')
    require(lead['queries'] and all(sha(D/'game'/k)==v for k,v in lead['queries'].items())
            and any(item['id']==CLIP for k in lead['queries'] for item in read(D/'game'/k)['items']),
            'Source not present in the pinned query')
    provenance(obs,lead,read(source),read(evidence))
    active()
    require(not any(t.get('clip')==CLIP for p in (P/'plans').glob('*.json')
                    for t in read(p).get('gameShots',{}).values()), 'Recheck prior clip usage')
    cuts = requests(obs,read(survey),read(draft))
    return dict(n=112,clip=CLIP,priorClip=obs['priorClip'],source=SOURCE,evidence=obs['evidence'],
                sourceBytes=review['sourceBytes'],draft=obs['draft'],observation=PIN,study=obs['study'],
                lead=lead['source'],queries=lead['queries'],search=SEARCH,survey=review['survey'],
                surveySheet=review['sheet'],method=sha(Path(__file__)),analyzer=ANALYZER,
                credit=obs['credit'],guardFrames=field.GUARD,dimensions=[1920,1080],sourceAudio=False,
                denseSide=SIDE,densePerPage=PAGE,**field.FLAGS),cuts


def output(identity):
    return ROOT/('inspect112-'+digest(identity)[:16])/'frames.json'


def windows(items, timing):
    pts = timing['packetPts']
    require(timing['timeBase']==[1,30000] and pts and all(type(t) is int for t in pts)
            and pts==sorted(pts) and timing['packetCount']==len(pts), 'Unexpected packet clock')
    cuts = {}
    for key,item in items.items():
        cut = field.window(item,timing,[])
        require(item['anchorPts'] in cut['pts'], 'Observed PTS absent from source')
        anchor = cut['pts'].index(item['anchorPts'])
        # Include the survey frame in the paired 12-up views and the dense pages.
        indices = cut['detailIndices']
        indices[min(range(len(indices)),key=lambda i:abs(indices[i]-anchor))] = anchor
        cuts[key] = dict(cut,anchorFrame=anchor)
    return cuts


def page(key,n,offset):
    stop = min(n,offset+PAGE)
    return dict(file=f'{key}-375-{offset//PAGE:02}.jpg',first=offset,stop=stop,
                width=SIDE*COLS,height=(SIDE+21)*((stop-offset+COLS-1)//COLS))


class DensePages:
    """Tee each checked RGB image into one extra 4-column phone page.

    field.inspect is the only caller of to_image. It seeks, verifies presentation
    order and uses that same RGB frame for its original and crop fingerprints.
    """
    def __init__(self, media, key, cut, folder):
        self.media,self.key,self.cut,self.folder = media,key,cut,folder
        self.pages = []
        self.count = 0
        self.canvas = None

    def seek(self,*args,**kwargs):
        return self.media.seek(*args,**kwargs)

    def decode(self,video):
        for frame in self.media.decode(video):
            yield SimpleNamespace(pts=frame.pts,time_base=frame.time_base,
                                  to_image=partial(self.image,frame))

    def image(self,frame):
        from PIL import Image, ImageDraw
        raw = frame.to_image()
        require(raw.mode=='RGB' and raw.size==(1920,1080), 'Wrong native image')
        if not self.cut['startPts']<=frame.pts<self.cut['stopPts']:
            return raw
        j,n = self.count,len(self.cut['pts'])
        require(j<n and frame.pts==self.cut['pts'][j], 'Dense page clock drift')
        if j%PAGE==0:
            self.layout = page(self.key,n,j)
            self.canvas = Image.new('RGB',(self.layout['width'],self.layout['height']),'#101d30')
        x,y,w,h = self.cut['viewport']
        tile = raw.crop((x,y,x+w,y+h)).resize((SIDE,SIDE),Image.Resampling.LANCZOS)
        left,top = j%COLS*SIDE,(j%PAGE)//COLS*(SIDE+21)
        self.canvas.paste(tile,(left,top))
        anchor = j==self.cut['anchorFrame']
        label = f'{self.key}   {j:03}   PTS {frame.pts}   {float(frame.pts*TIME_BASE):.5f}s'
        ImageDraw.Draw(self.canvas).text((left+4,top+SIDE+3),label+('   SURVEY' if anchor else ''),
                                       fill='#ffda7c' if anchor else '#f5faff')
        self.count += 1
        if self.count==self.layout['stop']:
            sig = field.save(self.canvas,self.folder/self.layout['file'])
            self.pages.append(dict(self.layout,sha256=sig))
            self.canvas = None
        return raw


def inspect(media,video,key,cut,folder):
    pages = DensePages(media,key,cut,folder)
    result = field.inspect(pages,video,key,cut,folder)
    require(pages.count==len(cut['pts']) and pages.canvas is None, 'Missing square views')
    return dict(result,densePages=pages.pages)


def evidence(identity,timing):
    return dict(identity,clock=timing,clockSha=digest(timing),sourceRehashed=True,decoded=True,
                units='start <= display PTS / 30000 < end. All frame ranges are half-open.',
                rgbHash='SHA-256 of full and cropped RGB24 before JPEG.',
                duplicateIndex='Index of the second adjacent equal image. Zero begins the candidate.',
                denseLayout='All inside frames at 375 px. Row major. SURVEY labels the original sample.')


def verify(path,identity,items):
    """Recheck a completed, immutable inspection without opening the input movie."""
    report = read(path)
    timing = report['clock']
    cuts = windows(items,timing)
    rebuilt = field.clock(timing['packetPts'],TIME_BASE,timing['streamStartPts'])
    require(all(timing[k]==v for k,v in rebuilt.items() if k!='demuxOrderSha')
            and re.fullmatch('[0-9a-f]{64}',timing['demuxOrderSha']), 'Inconsistent packet statistics')
    field.verify(path.parent,evidence(identity,timing),cuts)
    for key,cut in cuts.items():
        n = len(cut['pts'])
        for offset,entry in zip(range(0,n,PAGE),report['shots'][key]['densePages'],strict=True):
            sheet = page(key,n,offset)
            require(entry==dict(sheet,sha256=sha(path.parent/sheet['file'])), 'Changed phone page')
    return sum(len(c['pts']) for c in cuts.values())


def previous(path):
    # Preserve even a partial folder left by an earlier driver. Never resume
    # by writing new pages beside old ones or by opening the movie again.
    for pattern in ('inspect112-*','field-*','contact-*'):
        for folder in ROOT.glob(pattern):
            if folder!=path.parent or not path.is_file():
                raise FileExistsError('Inspect existing candidate study '+str(folder))
    return path.is_file()


def run(pin=None):
    if pin is not None:
        require(pin==PIN, 'Supply the full SHA-256 of the 112 observation')
    identity,items = prepare()
    path = output(identity)
    for key,v in items.items():
        print(key,v['start'],v['end'],v['viewport'],'survey PTS',v['anchorPts'],flush=True)
    if previous(path):
        print('Existing inspection',path,sha(path),flush=True)
        return path
    if pin is None:
        print('Metadata only. Planned report',path)
        return path
    with reserve('inspect112-source-windows'):
        require(prepare()==(identity,items), 'Inputs changed during wait')
        if previous(path):
            print('Existing inspection',path,sha(path),flush=True)
            return path
        require(VIDEO.resolve().is_relative_to(D.resolve()) and path.resolve().is_relative_to(Q.resolve())
                and VIDEO.stat().st_size==identity['sourceBytes'] and sha(VIDEO)==SOURCE,
                'Unexpected source bytes or storage location')
        import av
        path.parent.mkdir(exist_ok=False)
        with av.open(str(VIDEO)) as media:
            video = field.stream(media)
            require(video.time_base==TIME_BASE,'Different stream clock')
            timing = field.clock([p.pts for p in media.demux(video) if p.size],
                                 video.time_base,video.start_time)
        cuts = windows(items,timing)
        with av.open(str(VIDEO)) as media:
            video = field.stream(media)
            require(video.time_base==TIME_BASE and video.start_time==timing['streamStartPts'],
                    'Changed source clock')
            video.thread_count = 2
            shots = {}
            for key,cut in cuts.items():
                active()
                shots[key] = inspect(media,video,key,cut,path.parent)
        require(prepare()==(identity,items) and sha(VIDEO)==SOURCE, 'Inputs changed during review')
        store(path,dict(evidence(identity,timing),shots=shots,shotsSha=digest(shots)))
        total = verify(path,identity,items)
    print('Inspected',total,'candidate frames',path,sha(path),flush=True)
    return path


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument('--inspect',metavar='OBSERVATION_SHA256')
    run(parser.parse_args().inspect)
