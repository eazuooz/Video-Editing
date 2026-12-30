"""The measured TABS edit. G3 also uses the inspected lead-in from scout 323.

The trial binds the exact frame count, source interval, audio edges and
leg comparison. Unchanged camera, cover, archive, rights and sample rate.
"""
from hashlib import sha256
from PIL import Image
import game119 as base
from game119 import (BASE, SHOTS, stream, digest, binding, CLIP, COPY, COVER, PLAN, RECEIPT, STEP, POINTER_OFF,
                     SOURCE, TARGETS, _check, _read, _records, _word, cover_row, frames,
                     require, sha, P, D, revised_game)

NOTE = 'trials/119-alignment-v1.json'
SOURCES = {**base.SOURCES,NOTE:'9fa4e5d27747bff59d3a19b6a1620a38baa459e0f5e67577feb1020dafa0ef11',
           'game119.py':'d288d10d1e16b3453fdcd7b302cf899f5906dcfa35785b42e101a752f737787f'}
BOUNDS = {**base.BOUNDS,'G3':(18946,19122,540,900)}


def _trial():
    note=_read(binding.local(P/NOTE,P),SOURCES[NOTE])
    require(note['n']==119 and note['plan']==PLAN and note['source']==sha_record()
            and note['rate']==[60000,1001] and note['timeBase']==[1,60000]
            and note['localReviewOnly'] and not note['sourceAudio'] and not note['publicUseConfirmed']
            and note['selection']==sha(P/'trials/119-selected-listen-v1.json'),
            'Check post-voice TABS selection and original game')
    return note


def sha_record():
    return _read(binding.PLAN,PLAN)['gameSource']['videoRecordSha']


def _tracks(group,record):
    name=group[0]['shot']
    cut,=record['cuts']
    cert=_trial()['runs'][name]
    word,ident,observed=TARGETS[name]
    lo,hi,x,w=BOUNDS[name]
    first,stop=cert['interval']
    require([c['id'] for c in group]==record['cues']==cert['cues'] and cut['window']==name
            and cert['proof']==record['proof'] and cert['viewport']==cut['viewport']==[x,0,w,w]
            and cut['sourceFrames']==list(base.BOUNDS[name][:2]) and lo<=first<stop<=hi
            and stop-first<=cut['frames'] and first<=observed<stop,
            'Outside reviewed TABS window')
    focus,=[c for c in group if c['id']==ident]
    hit=cert['onsetSourceFrame']
    require(cert['word']==focus['changes']['phrase']==word and cert['id']==ident
            and [_word(focus),focus['start48'],focus['end48']]==cert['spoken']
            and hit==first+_word(focus)-group[0]['start'] and (hit==observed or
            (name=='G2' and hit<observed<hit+(focus['changes']['end48']+799)//800-_word(focus))),
            'Changed word or observed anchor')
    output=[]
    pos=first
    for c in group:
        require(c['shot']==name and c['start']==cert['start']+pos-first and c['count']>0,
                'Discontinuous game')
        end=pos+c['count']
        output.append(dict(sourcePts=list(range(pos*STEP,end*STEP,STEP)),
                  sourceFrame=pos+_word(c)-c['start'],sourceSha=record['sha256'],
                  viewport=list(cut['viewport']),sourceAudio=False,clip=CLIP,window=name))
        pos=end
    require(pos==stop,'Changed shot duration')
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
    trial=_trial()
    require(job['gate']['listen']==trial['selection'] and job['pcmSha']==trial['pcm']
            and job['frames']==trial['frames'] and job['samples48']==trial['samples48'],
            'Wrong narration or frame count')
    for name,cert in trial['runs'].items():
        for f in cert['samples']:
            r=rows[name,f['pts']]
            require(all(r[k]==v for k,v in f.items()),'Different gameplay samples')
    return rows


def prepare(job):
    """For use inside the assembly guard only. Never decode the sibling file."""
    plan = _read(binding.PLAN,PLAN)
    log = _records(plan)
    rows = index(job,plan,log)
    require(sha(binding.local(SOURCE,D))==log['source'],'Changed game source')
    return rows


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
