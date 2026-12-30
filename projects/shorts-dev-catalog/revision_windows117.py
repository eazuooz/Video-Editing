"""Inspect archived, silent game footage for 117–119. No copy, selection or publication.

The default prints proposals after metadata and path checks only. --observe N DIGEST
requires the production wrapper and lease. G1–G3 are separate excerpts. Additional
views and cover inspect overlapping pixels, never additional playable segments.
"""
from bisect import bisect_left
from fractions import Fraction
from pathlib import Path
import sys

import prep119
import revision_windows as rev
import scene_windows as field
import sibling_manifest as catalog
from scene_windows import require
from series import D, O, P, Q, R, disk, guard, read, reserve, sha


LESSONS = {
    117: ('B70', 'eej5sBg9_fQ', 691864798, '86aea202339eb765861898e987d69479a4beb744cf4f74f0c727ff0c4391a659'),
    118: ('B71', '5p5nyeQ-l2I', 147120672, 'f4240775f0d3813f9b38cf1f8298c9cfb7748c3bdfaf41741bbc7a69e5d1fb25'),
    119: ('B73', 'ColqWCqbJhs', 478054291, 'b7dc2a36de03d75787f75a0adc6fea09e7dc4676c18352d0dfe32beee4bb89d1'),
}
METHODS = {
    'scene_windows.py': '504a5f72bfdb405d8c35fbde2f962dd1bd3e3a6a391d33f966fa1138762c225c',
    'revision_windows.py': '38f7d8144beba7513eb04b0b1ec0361b69d8779a810bfa964e93e24058cd311d',
    'prep119.py': '337afbdd442f8e1bf48c4952c9d6e2061e36df09130d68db368684d091377f2f',
}
REVIEW = P/'trials/sibling-117-119-story-review-v1.json'
FORZA = P/'trials/117-forza-prep-v1.json'
ORDER = ('G1','G2','G3')
COVER = {117: ('G1',485.7), 118: ('G1',216.6), 119: ('G2',144.5)}
CHECKS = {
    117: 'Compare rear lights and pavement, trees and car, then left-car visibility in all three crops.',
    118: 'Check button, pen turn and earlier outline. Exclude chat, names, answers and browser UI from every crop.',
    119: 'Track a soldier, find the club, then track a landing. Replace G3 if obscured. Do not infer hidden contact.',
}


def checked(path, expected):
    obj, actual = catalog.document(path)
    require(actual == expected, f'Changed {path.name}')
    return obj


def pending(n):
    entries, old, claims, records, remaining = catalog.scope()
    require(n in remaining and n not in old and n in records and claims[n]['state']=='local-final-review'
            and entries[n]['refs']==[LESSONS[n][0]] and not any(p.exists() for p in
            (P/f'plans/{n}.json',P/f'delivery/{n}.json',O/str(n),Q/str(n)/'pilot.json')),
            'Expected an unregistered revision with a protected sibling')


def source_at(base,clip,size,evidence):
    root = base/'game'/clip
    video = root/'game.mp4'
    ev = root/'evidence.json'
    require(all(p.resolve(strict=True)==base.resolve(strict=True)/'game'/clip/p.name
                and p.is_file() for p in (ev,video)) and video.stat().st_size==size,
            'Check source name, size or storage')
    return video, checked(ev,evidence)


def provenance(n,base,story,orig,receipt):
    code,clip,size,_ = LESSONS[n]
    src = base['gameSource']
    archive,ev = source_at(catalog.ROOT,clip,size,src['evidenceSha'])
    stream, = ev['probe']['streams']
    prior, = story['sourceFootage']
    credit, = receipt['sources']
    require(all(src[k]==v for k,v in prior.items()) and all(ev[k]==v for k,v in credit.items())
            and src['id']==ev['id']==clip==base['clip'] and Path(src['file'])==archive
            and ev['name']=='game.mp4' and ev['sha256']==src['videoRecordSha']
            and ev['url']==src['url']=='https://www.youtube.com/watch?v='+clip
            and ev['url']!=base['reference']['url']==story['source'] and story['code']==code
            and ev['author']==src['author'] and ev['title']==src['title']
            and ev['license']==src['licenseRecord']=='Creative Commons Attribution license (reuse allowed)'
            and all(obj['silentVideoOnly'] and obj['localReviewOnly'] and not obj['publicUseConfirmed']
                    for obj in (ev,src)) and stream['codec_type']=='video'
            and (stream['width'],stream['height'])==(1920,1080)
            and stream['avg_frame_rate']==src['fps']==('60/1' if n==117 else '60000/1001'),
            'Wrong source, scope, credit, or stream')
    require(orig['coverAt']==receipt['cover']['seconds'] and receipt['cover']['shot']==clip,
            'Prior cover mismatch')
    # Prefer a separately verified catalog copy if one is provided. Never stage or modify it.
    current = archive
    if (D/'game'/clip).exists():
        current,_ = source_at(D,clip,size,src['evidenceSha'])
    return dict(clip=clip,sourcePath=current.as_posix(),archive=archive.as_posix(),
                source=ev['sha256'],sourceBytes=size,evidence=src['evidenceSha'],sourceAudio=False,
                credit={k:ev[k] for k in ('title','url','author','license')},channel=ev['channel'],
                dimensions=[1920,1080],rateRecord=src['fps'],secondsRecord=ev['probe']['format']['duration'])


def views(n,shot,g,prior):
    if n==117:
        return g['viewportTests']
    if n==119:
        return [prep119.candidate(shot,g,prior)['viewportXYWH']]
    # Inspect the actual drawing area and a tighter view to check privacy and loss of detail.
    x,y,w,h = g['oldCrop']
    require((w,h)==(778,718) and y==262, 'Drawing geometry')
    return [[x-104,96,984,984],[x,232,778,778]]


def requests(n,lesson,base,story,orig,edit,duration):
    scout = {}
    if n==117:
        prep = checked(FORZA,'f3ed3456d4825ea961613a96ff44d2f409f09be6d6d04a285c3a8329e5a7cf83')
        require(prep['candidateSha']==LESSONS[n][3]
                and prep['source']['coverCandidate']['sheetLabelSec']==COVER[n][1],'Forza study')
        scout = {r['shot']:r['scoutSeconds'] for r in prep['source']['windows']}
    if n==118:
        cover = base['gameSource']['cover']
        require((cover['sourceWindow'],cover['candidateSec'])==COVER[n] and not cover['confirmed']
                and cover['excludedSec']==orig['coverAt']==218.5, 'Do not reuse old cover')
    if n==119:
        require(orig['coverAt']==COVER[n][1], 'TABS cover search')
    require(tuple(base['gameCandidates'])==ORDER and len(lesson['lines'])==(71 if n==117 else 67)
            and [(r['id'],r['shot']) for r in lesson['lines']]==[(r['id'],r['shot']) for r in base['lines']],
            'Cue order changed')
    result = {}
    for name,g in base['gameCandidates'].items():
        previous = g['siblingShot']
        prior = story['shots'][previous]
        old = orig['shots'][previous]
        cut, = [s for s in edit['shots'] if s['shot']==previous]
        a,b = g['sourceSec']
        cues = [l['id'] for l in lesson['lines'] if l['shot']==name]
        require(cues and cues==g['cues'] and g['clip']==prior['src']==old['src']==LESSONS[n][1]
                and old['type']==cut['type']=='game' and old['in']==a and prior['sourceSec']==[a,b]
                and prior['crop']==old['crop']==g['oldCrop'] and prior['f60']==[cut['a'],cut['b']]
                and abs(b-a-(cut['b']-cut['a'])/60)<1e-6 and not g['confirmed']
                and g['observe'].strip() and g['reshoot'].strip(), f'Check {name} and prior edit')
        lo,hi = scout.get(name,(round(a-1,6),round(b+1,6)))
        require(0<lo<a<b<hi<float(duration),'Insufficient boundary context')
        field.disjoint(lo,hi,result.values())
        for j,viewport in enumerate(views(n,name,g,prior)):
            x,y,w,h = viewport
            require(all(type(k) is int for k in viewport) and w==h>=778 and
                    0<=x<=1920-w and 0<=y<=1080-h,'Invalid square viewport')
            tag = name if j==0 else name+chr(97+j)
            result[tag] = dict(shot=name,cues=cues,original=[a,b],start=lo,end=hi,viewport=viewport,
                               oldCrop=g['oldCrop'],note=g['observe'],inspect=g['reshoot'],
                               alternate=bool(j),confirmed=False)
    return result


def prepare(n):
    require(__debug__ and type(n) is int and n in LESSONS, 'Choose episode 117, 118 or 119')
    disk()
    pending(n)
    require(all(sha(P/f)==pin for f,pin in METHODS.items()),'Recheck inspection method')
    code,clip,_,pin = LESSONS[n]
    path = P/'drafts'/('119-revision-20261230.json' if n==119 else f'{n}-lesson-v2.json')
    lesson = checked(path,pin)
    base = checked(P/lesson['base'],lesson['baseSha256']) if n==118 else lesson
    require(lesson.get('clipCandidate',lesson.get('clip'))==clip and all(
            d['n']==n and d['code']==code and d['status']=='draft' and d['localReviewOnly']
            and not any(d.get(k) for k in ('finalCapture','scriptLocked','selected','voiceTimed',
            'humanApproved','publicUseConfirmed','uploaded','reviewComplete')) for d in (lesson,base)),
            'Recheck local draft')
    pins = {R/key:v for key,v in base['inputsSha256'].items()}
    require(pins[catalog.ROOT/'game'/clip/'evidence.json']==base['gameSource']['evidenceSha'],
            'Evidence lineage')
    review = checked(REVIEW,pins[REVIEW])
    story, = [row for row in review['rows'] if row['n']==n]
    require(review['queueSha']==catalog.QUEUE,'Recheck reference survey')
    prior = catalog.SIBLING/f'plans/{n}.json'
    receipt = catalog.SIBLING/f'records/{n}.json'
    ed = catalog.ROOT/f'work/{n}/edit.json'
    orig,record,edit = (checked(p,pins[p]) for p in (prior,receipt,ed))
    require(orig['n']==record['n']==n and pins[prior]==record['planSha']==edit['planSha']
            and record['shots']==edit['shots'] and not any(clip in p.read_text(encoding='utf-8-sig')
            for folder in (P,catalog.SIBLING) for p in (folder/'plans').glob('*.json') if p!=prior),
            'Changed sibling or gameplay shared by another edit')
    media = provenance(n,base,story,orig,record)
    shots = requests(n,lesson,base,story,orig,edit,media['secondsRecord'])
    shot,sec = COVER[n]
    return dict(n=n,game=lesson['game'],draft=pin,base=lesson.get('baseSha256',pin),review=pins[REVIEW],
                priorPlan=pins[prior],priorEdit=pins[ed],priorRecord=pins[receipt],requests=shots,
                coverSearch=dict(shot=shot,seconds=sec,legacy=orig['coverAt'],selected=False),
                inspect=CHECKS[n],method=METHODS['scene_windows.py'],driver=sha(Path(__file__)),
                guardFrames=field.GUARD,**media,**field.FLAGS)


def cuts(info,clock):
    """Exact presentation timestamps. Only independent body ranges must be disjoint."""
    out = {}
    for name,row in info['requests'].items():
        if row['alternate']:
            primary = out[row['shot']]
            require(all(row[k]==primary[k] for k in ('start','end','cues','original')),
                    'Comparison must use the same frames')
            out[name] = dict(primary,**row)
        else:
            require(name==row['shot'] and name in ORDER,'Unexpected shot')
            out[name] = field.window(row,clock,out.values())
    spec = info['coverSearch']
    source = out[spec['shot']]
    t = Fraction(str(spec['seconds']))
    require(source['original'][0]<=t<source['original'][1],'Cover outside original range')
    # 12 thumbnails in chronological order. Slot 6 is the first displayed frame at or after t.
    cover = field.window(dict(source='game',shot=spec['shot'],start=float(t-Fraction(1,4)),
                              end=float(t+Fraction(1,4)),viewport=source['viewport'],
                              alternate=True,confirmed=False),clock,[])
    index = bisect_left(cover['pts'],t/Fraction(*clock['timeBase']))
    slots = [index+j for j in (-12,-9,-6,-3,-2,-1,0,1,2,3,6,9)]
    require(slots[0]>=0 and slots[-1]<len(cover['pts']) and source['firstFrame']<=cover['firstFrame']
            and cover['endExclusive']<=source['endExclusive'],'Insufficient cover context')
    out['cover'] = dict(cover,detailIndices=slots,centerSlot=6,targetPts=cover['pts'][index],
                        targetFrame=cover['firstFrame']+index,requestedSecond=spec['seconds'])
    return out


def compare(shots):
    for name,s in shots.items():
        if name in ORDER:
            continue
        primary = shots[s['shot']]
        i = s['firstFrame']-primary['firstFrame']
        j = s['endExclusive']-primary['firstFrame']
        require(0<=i<j<=len(primary['pts']) and all(primary[k][i:j]==s[k]
                for k in ('pts','fullFrameHashes')), 'Changed pixels in repeated observation')
        if name=='cover':
            require(primary['viewport']==s['viewport'] and primary['pixels'][i:j]==s['pixels'],
                    'Cover not from the observed game frames')


def active(g,n):
    rev.active(g)
    pending(n)
    require(not any((p.info['name'] or '').lower().startswith('unrealeditor')
                    for p in g.psutil.process_iter(['name']))
            and not any((catalog.ROOT/'work').glob('*worker.json')), 'External worker or editor')


def target(info):
    folder = Q/str(info['n'])/('revision-source-'+info['clip']+'-'+field.digest(info)[:16])
    require(folder.resolve()==D.resolve()/'review'/str(info['n'])/folder.name,'Unexpected destination')
    return folder


def extract(n,key):
    info = prepare(n)
    require(field.digest(info)==key,'Review the current proposal first')
    folder = target(info)
    dest = folder/'frames.json'
    source = Path(info['sourcePath'])
    g = guard()
    with reserve('revision-source-'+info['clip']):
        active(g,n)
        require(prepare(n)==info and sha(source)==info['source'],'Source or proposal changed')
        active(g,n)
        import av
        with av.open(str(source)) as media:
            v = field.stream(media)
            require(v.codec_context.name=='h264','Unexpected codec')
            clock = field.clock([p.pts for p in media.demux(v) if p.size],v.time_base,v.start_time)
        windows = cuts(info,clock)
        base = Fraction(*clock['timeBase'])
        rate = Fraction(info['rateRecord'])
        irregular = {k:[i for i,(a,b) in enumerate(zip(c['pts'],c['pts'][1:]),1)
                        if (b-a)*base*rate!=1] for k,c in windows.items()}
        identity = dict(info,clock=clock,sourceRehashed=True,decoded=True,bodySearches=list(ORDER),
                        comparisonOnly=[k for k in windows if k not in ORDER],cadenceExceptions=irregular,
                        units='start <= presentation timestamp * timeBase < end. Seconds, not edit counts.',
                        rgbHash='Full RGB24 and square crop before JPEG. Only for local review.',
                        coverSheet='cover-detail.jpg',coverSelected=False)
        active(g,n)
        folder.mkdir(exist_ok=True)
        require(all(p.is_file() and p.resolve()==folder.resolve()/p.name for p in folder.iterdir()),
                'Unexpected output entry')
        if not dest.exists():
            shots = {}
            for name,cut in windows.items():
                active(g,n)
                part = folder/(name+'.json')
                if not part.exists():
                    with av.open(str(source)) as media:
                        video = field.stream(media)
                        require(video.time_base==base,'Decoder clock changed')
                        video.thread_count = 2
                        row = field.inspect(media,video,name,cut,folder)
                    rev.save_new(part,row)
                row = read(part)
                require(all(row[k]==v for k,v in cut.items()) and all(
                        row[k]==f'{name}-{k}.jpg' and sha(folder/row[k])==row[pin]
                        for k,pin in field.SHEETS),'Changed shot or sheet')
                shots[name] = row
            compare(shots)
            active(g,n)
            require(prepare(n)==info and sha(source)==info['source'],'Input changed during inspection')
            active(g,n)
            rev.save_new(dest,dict(identity,shots=shots,shotsSha=field.digest(shots)))
        field.verify(folder,identity,windows)
        result = read(dest)['shots']
        compare(result)
        require(all(read(folder/(name+'.json'))==s for name,s in result.items()),'Part changed')
        print(n,dest,sha(dest),{k:len(w['pts']) for k,w in windows.items()},flush=True)


if __name__=='__main__':
    if len(sys.argv)==1:
        for n in LESSONS:
            info = prepare(n)
            print(n,info['clip'],field.digest(info),list(info['requests']),target(info))
    elif len(sys.argv)==4 and sys.argv[1]=='--observe':
        extract(int(sys.argv[2]),sys.argv[3])
    else:
        raise SystemExit('Metadata only by default. Use --observe N proposal-digest for one source.')
