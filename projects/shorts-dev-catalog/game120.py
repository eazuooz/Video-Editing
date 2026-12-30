"""Tetris Effect #120. Preserve the exact recorded 16/17 ms packet sequence.

Only prepare(job) and Reader touch the silent source. Call them inside the
existing assembly reservation. Use a separate reader for the poster. A
sampleOnly observation in the lesson is not a new draw or a speech anchor.
"""
from fractions import Fraction
from hashlib import sha256

import bind120 as binding
import revised_game
from revised_game import _read
from scene_windows import digest, require, stream
from series import D, P, sha
from speech_review import clean


PLAN = '19ae60f31881d6da788fa97224800f95ac8befd1fd8ff955ea137558ea8cd423'
SOURCES = {
    'plans/120.json':PLAN,
    'trials/120-game-selection-v1.json':'8f9c2429d5841fc2b0d0d0836b05d20723c1851d3e8d102e2f0f5f72d03b3aba',
    'trials/120-windows-v1.json':'7da1ea9317da2175effcdf8ca82bb94954595e7aee1993feb7b5127ed6204ec7',
    'drafts/120-lesson-v3.json':'70caa566180c9ef3bc9584ccf5d5d6a25ee9baa6cc3297641d305376bd6d4172',
    'inspect120.py':'43501175ebe9785c78c3941a5b156c3a533f5a7b43e263c64c24ae8407130729',
    'prep120.py':'930d0b0afd5157909fb0e3fadc6c4b80373e31f39201549a760bbe0219aa86c0',
    'bind120.py':'5a5d29f40e895e9f54ba046f7cda89b45519ac6898f8fd895a59342a0c06708e',
    'bind115.py':'a2f6a81b86eda603ca9838351cb2f497312d8995d7cca1c37664d55a71417691',
    'scene_windows.py':'504a5f72bfdb405d8c35fbde2f962dd1bd3e3a6a391d33f966fa1138762c225c',
    'revised_game.py':'c66bfbe60f4021d3c24890d3ff70776316e7182f8380607939954c5acd99e6b0',
    'speech_review.py':'487965abb4764a6f16b1d6ffd255636fb071288cc334aea659018f3da4ce284a',
}
CLIP = 'Qhiagc1pmUg'
SOURCE = D/'game'/CLIP/'game.mp4'
FIELD = binding.FIELD/'frames.json'
SHOTS = '4499f584c3016ff761aa97089449455ba879ad2480b179b8aa85babb56c57cd2'
BASE = Fraction(1,1000)
VIEW = (420,0,1500,1080)
WINDOWS = {'G1':'G1a','G2':'G2b'}
BOUNDS = {'G1':(9501,9945),'G2':(26322,26724)}
TARGETS = {'G1':('긴 막대가',2,9581),'G2':('한 번씩만',27,26540)}
MARKS = {'G1':(0,42,69,80,93,120,241,281),'G2':(0,72,109,218,291,364)}
COVER, COVER_PTS = 9581,159684


def _records(plan):
    """Cross-check the original packet log and selected v3 sheets using text evidence only."""
    require(__debug__ and all(sha(binding.local(P/k,P))==pin for k,pin in SOURCES.items())
            and binding.signature(plan)==PLAN and plan['n']==120 and plan['code']=='B74'
            and plan['clip']==CLIP and plan['status']=='locked' and plan['scriptLocked']
            and plan['localReviewOnly'] and not plan['publicUseConfirmed'] and not plan['sourceAudio'],
            'Wrong locked Tetris Effect input')
    study = _read(P/'trials/120-game-selection-v1.json',plan['gameReview'])
    draft = _read(P/'drafts/120-lesson-v3.json',plan['story'])
    log = _read(binding.local(FIELD,D),study['frames'])
    ev = _read(binding.local(SOURCE.with_name('evidence.json'),D),study['evidence'])
    track, = ev['probe']['streams']
    require(log['n']==study['n']==120 and log['clip']==ev['id']==study['clip']==CLIP
            and ev['name']=='game.mp4' and ev['url']=='https://www.youtube.com/watch?v='+CLIP
            and ev['sha256']==log['source']==study['source'] and log['evidence']==study['evidence']
            and ev['author']=='Lazy 4k' and ev['license']=='Creative Commons Attribution license (reuse allowed)'
            and log['credit']==study['credit']=={k:ev[k] for k in ('author','url','title','license')}
            and (track['codec_type'],track['width'],track['height'])==('video',1920,1080)
            and not ev['publicUseConfirmed'] and all(r['localReviewOnly'] and not r['sourceAudio']
            and not r['publicUseConfirmed'] for r in (log,study)),'Check source, scope or attribution')
    clock = log['clock']
    require(log['method']==SOURCES['inspect120.py'] and log['analyzer']==SOURCES['scene_windows.py']
            and log['manifest']==SOURCES['trials/120-windows-v1.json'] and log['guardFrames']==6
            and not log['excluded'] and log['decoded'] and log['sourceRehashed']
            and digest(log['shots'])==log['shotsSha'] and clock['timeBase']==[1,1000]
            and clock['firstPts']==clock['streamStartPts']==0 and not clock['repeatedPts']
            and clock['packetCount']==len(clock['packetPts'])==42805
            and clock['intervals']==[[16,14268],[17,28536]],'Changed source cadence or observation')
    require(plan['lines']==draft['lines'] and plan['constraints']==study['constraints']
            and plan['gameShots']==binding.games(draft,study),'Game selection changed')
    shots = {}
    for name,key in WINDOWS.items():
        raw = shots[name] = log['shots'][key]
        lo,hi = BOUNDS[name]
        cut, = plan['gameShots'][name]['cuts']
        require(raw['shot']==name and cut['window']==key and cut['sourceFrames']==[lo,hi]
                and raw['pts']==cut['pts']==clock['packetPts'][lo:hi]
                and raw['before']==clock['packetPts'][lo-6:lo] and raw['after']==clock['packetPts'][hi:hi+6]
                and raw['stopPts']==raw['after'][0] and not raw['adjacentEqualFrames']
                and not raw['adjacentEqualCrops'] and all(0<=i<hi-lo for i in MARKS[name]),
                'Wrong crop sequence '+name)
    require(digest(shots)==SHOTS,'Changed selected Tetris Effect observations')
    return dict(shots=shots,source=log['source'],evidence=log['evidence'],credit=log['credit'])


def _word(c):
    """A merged word such as 일곱조각을 contributes its complete outside edges."""
    m = c.get('changes')
    require(isinstance(m,dict) and m['phrase']==c['spokenKo']
            and all(type(c[k]) is int for k in ('start','count','start48','end48','firstWord',
                    'afterWord','captionStart','captionEnd','anchorFrame'))
            and all(type(m[k]) is int for k in ('frame','start48','end48','firstWord','afterWord'))
            and 0<=c['firstWord']<=m['firstWord']<m['afterWord']<=c['afterWord']
            and isinstance(m['words'],list) and len(m['words'])==m['afterWord']-m['firstWord']
            and 0<=c['start48']<=m['start48']<m['end48']<=c['end48']
            and c['start']<=c['captionStart']==(c['start48']+799)//800<=c['anchorFrame']
            and c['anchorFrame']==m['frame']==(m['start48']+799)//800<(m['end48']+799)//800
            <=c['captionEnd']==(c['end48']+799)//800<=c['start']+c['count'],'Wrong word timing')
    target = clean(c['spokenKo'])
    words = [clean(w) for w in m['words']]
    require(target and all(words) and clean(c['ko']).count(target)==1 and ''.join(words).count(target)==1
            and target not in ''.join(words[1:]) and target not in ''.join(words[:-1]),
            'Missing or ambiguous game word')
    return c['anchorFrame']


def _tracks(group,record):
    name = group[0]['shot']
    phrase,ident,observed = TARGETS[name]
    lo,hi = BOUNDS[name]
    cut, = record['cuts']
    anchor, = record['anchors']
    focus, = [c for c in group if c['id']==ident]
    require([c['id'] for c in group]==record['cues'] and cut['window']==WINDOWS[name]
            and cut['sourceFrames']==[lo,hi] and cut['viewport']==[420,0,1080,1080]
            and cut['timeBase']==[1,1000] and focus['gameAnchor']==observed-lo
            and focus['spokenKo']==phrase==anchor['spokenKo'] and anchor['id']==ident
            and anchor['sourceFrame']==observed and anchor['sourcePtsMs']==cut['pts'][observed-lo],
            'Different sampled landmark')
    offset = observed-_word(focus)
    cursor = group[0]['start']
    result = []
    for c in group:
        hit = offset+_word(c)
        start,stop = cursor+offset,cursor+offset+c['count']
        require(name==c['shot'] and c['start']==cursor and lo<=start<=hit<stop<=hi,
                f'{name} exceeds the reviewed exposure')
        result.append(dict(sourceFrame=hit,sourcePts=cut['pts'][start-lo:stop-lo],
                           sourceSha=record['sha256'],sourceAudio=False,viewport=list(cut['viewport']),
                           clip=CLIP,window=cut['window']))
        cursor += c['count']
    if name=='G1':
        require(result[0]['sourceFrame']<lo+69 and cursor+offset>lo+93,
                'Show the gap before rotation and keep the first clear')
    return result


def attach_game(group,record):
    """Attach a contiguous, silent edit after the five spoken markers have been verified."""
    plan = _read(binding.PLAN,PLAN)
    require(group and group[0]['shot'] in WINDOWS and record==plan['gameShots'][group[0]['shot']]
            and [c['id'] for c in group]==record['cues'] and all(
            all(c.get(k)==v for k,v in plan['lines'][c['id']-1].items()) for c in group),
            'Use the locked game lines and selected slot')
    rows = _tracks(group,record)
    require(all(not c.keys() & row.keys() for c,row in zip(group,rows,strict=True)),'Already mapped')
    for c,row in zip(group,rows,strict=True):
        c.update(row)


def _check(plan,log):
    require(binding.signature(plan)==PLAN and digest(log['shots'])==SHOTS and
            log['source']==plan['gameShots']['G1']['sha256'] and
            log['credit']==plan['gameShots']['G1']['credit'] and
            log['evidence']=='409251b4fe87b13a4ea0b4ceef87ebaa617ab3e54570d4fa4856770317c5c04b',
            'Changed observations or credits')


def _row(log,name,index,at,ident):
    entry = log['shots'][name]
    pts = entry['pts']
    lo,hi = BOUNDS[name]
    require(0<=index<hi-lo and entry['firstFrame']==lo and entry['endExclusive']==hi,
            'Missing observed frame')
    return dict(frame=at,id=ident,shot=name,clip=CLIP,window=WINDOWS[name],scale='1/1000',
                pts=pts[index],endPts=pts[index+1] if index+1<len(pts) else entry['stopPts'],
                sourceFrame=lo+index,sourceIndex=index,viewport=VIEW,
                full=entry['fullFrameHashes'][index],crop=entry['pixels'][index])


def cover_row(plan,log):
    """Use the reviewed solid bar and hollow landing outline, independently of the edit."""
    _check(plan,log)
    pos = COVER-BOUNDS['G1'][0]
    row = _row(log,'G1',pos,None,None)
    require(pos==80 and pos in log['shots']['G1']['detailIndices'] and row['pts']==COVER_PTS,
            'Changed G1a cover')
    return row


def index(job,plan,log):
    """Verify both runs and bind all presentation times to native RGB digests."""
    _check(plan,log)
    gate = job['gate']
    require(job['n']==gate['n']==120 and job['plan']==gate['plan']==PLAN and job['fps']==60
            and job.get('rate',48000)==48000 and job['frames']==(job['samples48']+799)//800
            and gate['listened'] is gate['acceptedRaw'] is job['localReviewOnly'] is True
            and job['sourceAudio'] is False and gate['holds']==[] and gate['reviewed']==list(range(1,69))
            and len(job['cues'])==68,'Wrong local edit or listening scope')
    cursor = 0
    groups = {name:[] for name in WINDOWS}
    for c,line in zip(job['cues'],plan['lines'],strict=True):
        require(all(c[k]==v for k,v in line.items()) and type(c['start']) is type(c['count']) is int
                and cursor==c['start'] and c['count']>0,'Wrong Tetris Effect cue order')
        cursor += c['count']
        if c['shot'] in groups:
            groups[c['shot']].append(c)
        else:
            require(not {'sourceFrame','sourcePts','sourceSha'} & c.keys(),'Substituted footage')
    rows = {}
    for name,group in groups.items():
        for c,expected in zip(group,_tracks(group,plan['gameShots'][name]),strict=True):
            require(c.get('sourceAudio') is False and type(c.get('sourceFrame')) is int and
                    all(c.get(k)==v for k,v in expected.items()) and all(type(t) is int for t in c['sourcePts']),
                    'Changed crop, timing or credit')
            start = c['sourceFrame']-BOUNDS[name][0]-(c['anchorFrame']-c['start'])
            for j,pts in enumerate(c['sourcePts']):
                row = _row(log,name,start+j,c['start']+j,c['id'])
                require(row['pts']==pts and row['endPts']-pts in (16,17),'Wrong millisecond PTS')
                rows[name,pts] = row
    require(cursor==job['frames'] and job['gameFrames']==len(rows)==len({p for _,p in rows})
            and len(rows)+job['engineFrames']==cursor,'Incorrect local coverage')
    return rows


def samples(job):
    """Return actual output frames for the observed samples retained in a validated edit."""
    kept = []
    for c in job['cues']:
        if c['shot'] in WINDOWS:
            origin = c['anchorFrame']-c['sourceFrame']+BOUNDS[c['shot']][0]
            kept.extend(origin+i for i in MARKS[c['shot']] if c['start']<=origin+i<c['start']+c['count'])
    return sorted(kept)


def prepare(job):
    plan = _read(binding.local(binding.PLAN,P),PLAN)
    log = _records(plan)
    rows = index(job,plan,log)
    require(sha(binding.local(SOURCE,D))==log['source'],'Changed game source')
    return rows


def frames(first):
    import av
    with av.open(str(binding.local(SOURCE,D))) as media:
        video = stream(media)
        require(video.time_base==BASE and video.start_time==0,'Changed game clock')
        video.thread_count = 1
        media.seek(max(0,first-1000),stream=video,backward=True)
        for item in media.decode(video):
            require(type(item.pts) is int and item.time_base==BASE,'Missing game timestamp')
            if item.pts>=first:
                yield item


class Reader(revised_game.Reader):
    """Read full 1080px square pixels from a single cursor. Repeated paired calls share one frame."""
    def __call__(self,shot,pts):
        key = shot,pts
        require(shot in WINDOWS and type(pts) is int and key in self.rows,'Unplanned source time')
        row = self.rows[key]
        lo,hi = BOUNDS[shot]
        require(row['clip']==CLIP and row['window']==WINDOWS[shot] and row['shot']==shot
                and row['pts']==pts and row['viewport']==VIEW and row['endPts']-pts in (16,17)
                and lo<=row['sourceFrame']==lo+row['sourceIndex']<hi,'Wrong source entry')
        if self.last==key:
            return self.cached.copy()
        if self.last is None or self.last[0]!=shot or self.rows[self.last]['endPts']!=pts:
            self.close()
            self.cursor = frames(pts)
        try:
            frame = next(self.cursor,None)
            require(frame is not None and frame.pts==pts,'Shifted game presentation time')
            rgb = frame.to_image()
            require(rgb.mode=='RGB' and rgb.size==(1920,1080) and
                    sha256(rgb.tobytes()).hexdigest()==row['full'],'Changed source pixels')
            view = rgb.crop(VIEW)
            require(view.size==(1080,1080) and sha256(view.tobytes()).hexdigest()==row['crop'],
                    'Changed game crop')
            self.cached = view
        except Exception:
            self.close()
            raise
        self.last = key
        if row['frame'] is not None:
            self.seen.add(row['frame'])
        return self.cached.copy()
