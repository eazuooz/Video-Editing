"""Check pinned field candidates. Only --extract opens the silent source, inside reserve."""
import argparse
from bisect import bisect_left
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re

from production_scope import excluded
from series import D, O, P, Q, read, reserve, sha, store

INPUT = P/'trials/field-windows-v1.json'
PIN = '1d1566945baec7b393140607dc876c729265a2da0a68408886001a15f9cddf34'
CLIPS = {114:'_S_tG_8bMTA',116:'FZysTBC5850',117:'50MIn15K04I',119:'OMgQXnziN-U'}
GUARD = 6
SHEETS = (('review','sheet'),('wide','wideSha'),('detail','detailSha'),('edges','edgesSha'))
FLAGS = dict(localReviewOnly=True,selected=False,confirmed=False,continuousReview=False,
             continuousPlayback=False,humanApproved=False,visualApproval=False,publicUseConfirmed=False,
             uploaded=False,videoComplete=False)


def require(ok,reason):
    if not ok:
        raise ValueError(reason)


def digest(item):
    return sha256(json.dumps(item,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()


def bounds(item):
    require(all(type(item[k]) in (int,float) for k in ('start','end')),'Invalid second')
    a,b = [Fraction(str(item[k])) for k in ('start','end')]
    require(0<=a<b,'Invalid half-open interval')
    return a,b


def disjoint(a,b,prior):
    for item in prior:
        lo,hi = bounds(item)
        require(b<=lo or a>=hi,('Overlaps another excerpt',item))


def candidates(items,avoid,draft):
    names = Counter(item['shot'] for item in items)
    require(2<=len(items)<=4 and set(names)=={'G1','G2'},'Expected both game cues')
    result,seen = {},Counter()
    for item in items:
        shot = item['shot']
        key = shot if names[shot]==1 else shot+chr(97+seen[shot])
        seen[shot]+=1
        lo,hi = bounds(item)
        disjoint(lo,hi,[*avoid,*result.values()])
        x,y,w,h = item['viewport']
        require(all(type(v) is int and v%2==0 for v in (x,y,w,h)) and
                x>=0 and y>=0 and w==h>0 and x+w<=1920 and y+h<=1080,'Invalid square crop')
        cues = [r['id'] for r in draft['lines'] if r['shot']==shot]
        require(cues and item['note'].strip() and not draft['gameCandidates'][shot]['confirmed'],'Wrong cues')
        result[key]=dict(item,cues=cues,confirmed=False)
    return result


def prepare(n):
    """Metadata only. No PyAV import, game.mp4 access, image open, reservation or output."""
    require(__debug__ and n in CLIPS and sha(INPUT)==PIN,'Changed field-windows-v1.json or invalid episode')
    manifest = read(INPUT)
    episodes = manifest['episodes']
    require(set(episodes)==set(map(str,CLIPS)) and sum(len(e['windows']) for e in episodes.values())==13
            and manifest['localReviewOnly'] and not manifest['gameSelected'],'Study scope changed')
    e = episodes[str(n)]
    clip = CLIPS[n]
    draft,media = P/f'drafts/{n}-pilot.json',D/'game'/clip/'evidence.json'
    require(e['n']==n and e['clip']==clip and sha(draft)==e['draft'] and sha(media)==e['evidence'],
            'Draft, episode or evidence changed')
    script,meta = read(draft),read(media)
    require(script['n']==n and script['status']=='draft' and script['clip']==e['priorClip']==
            ('eisC5bdRlPs' if n==116 else clip),'Unexpected game replacement')
    stream, = meta['probe']['streams']
    require(meta['name']=='game.mp4' and meta['id']==clip and meta['sha256']==e['source']
            and all(meta[k]==v for k,v in e['credited'].items()) and
            (stream['codec_type'],stream['width'],stream['height'])==('video',1920,1080),
            'Wrong source or geometry')
    for survey in e['survey']:
        require(sha(Q/survey['timing'])==survey['sha256'],'Prior timing record changed')
    prior = []
    for old in sorted({v['n'] for v in e['avoid']}):
        for shot,t in read(P/f'plans/{old:03}.json')['gameShots'].items():
            if t['clip']==clip:
                prior.append(dict(n=old,shot=shot,start=t['start'],end=t['end']))
    require(sorted(prior,key=digest)==sorted(e['avoid'],key=digest),'Earlier game shots changed')
    cuts = candidates(e['windows'],prior,script)
    return dict(n=n,clip=clip,priorClip=e['priorClip'],source=e['source'],evidence=e['evidence'],
                draft=e['draft'],manifest=PIN,method=sha(Path(__file__)),credit=e['credited'],
                excluded=prior,guardFrames=GUARD,sourceAudio=False,dimensions=[1920,1080],**FLAGS),cuts


def active(n):
    require(n not in excluded() and n in read(O/'status.json')['remaining'] and not any(p.exists() for p in
            (P/f'delivery/{n}.json',P/f'plans/{n}.json',O/str(n)/'captioned.mp4',
             P.parent/f'shorts-dev-claude/records/{n}.json',
             D.parents[1]/f'shorts-dev-claude/v1/output/{n}/captioned.mp4')),'Episode no longer pending')


def clock(values,base,start):
    # Demux order can differ from presentation order. Preserve multiplicity.
    require(base>0 and values and all(type(p) is int for p in values),'Missing packet timestamp')
    pts = sorted(values)
    return dict(timeBase=[base.numerator,base.denominator],streamStartPts=start,firstPts=pts[0],
                lastPts=pts[-1],packetCount=len(pts),demuxOrderSha=digest(values),packetPts=pts,
                repeatedPts=[[t,c] for t,c in Counter(pts).items() if c>1],
                intervals=sorted([d,c] for d,c in Counter(b-a for a,b in zip(pts,pts[1:])).items()))


def window(item,timing,avoid):
    pts,base = timing['packetPts'],Fraction(*timing['timeBase'])
    # Use exact start PTS of each displayed frame. Never seek by mean rate.
    a,b = [bisect_left(pts,t/base) for t in bounds(item)]
    require(GUARD<=a and b-a>=12 and b+GUARD<=len(pts),'Missing frames or boundary context')
    for old in avoid:
        lo,hi = bounds(old)
        require(pts[b+GUARD-1]*base<lo or pts[a-GUARD]*base>=hi,
                ('Boundary context overlaps an earlier excerpt',old))
    require(all(y>x for x,y in zip(pts[a-GUARD:b+GUARD-1],pts[a-GUARD+1:b+GUARD])),
            'Duplicate display timestamp in candidate or context')
    inside = pts[a:b]
    count = len(inside)
    return dict(item,firstFrame=a,endExclusive=b,startPts=pts[a],lastPts=pts[b-1],stopPts=pts[b],
                pts=inside,seconds=[float(t*base) for t in inside],
                before=pts[a-GUARD:a],after=pts[b:b+GUARD],
                detailIndices=[j*(count-1)//11 for j in range(12)],
                edgeIndices=[*range(-GUARD,GUARD),*range(count-GUARD,count+GUARD)])


def checked_frames(frames,cut,base):
    expected = cut['before']+cut['pts']+cut['after']
    k = 0
    for frame in frames:
        require(type(frame.pts) is int and frame.time_base==base,'Wrong decoder clock')
        if not k and frame.pts<expected[0]:
            continue
        require(frame.pts==expected[k],('Decode order changed',expected[k],frame.pts))
        yield k-GUARD,frame
        k+=1
        if k==len(expected):
            return
    raise ValueError('Missing trailing frames')


def repeats(hashes):
    return [i for i in range(1,len(hashes)) if hashes[i]==hashes[i-1]]


def duplicates(full,crop,context):
    result = {}
    for name,field,values in (('Frames','full',full),('Crops','crop',crop)):
        seq = [s[field] for s in context[:GUARD]]+values+[s[field] for s in context[GUARD:]]
        result['adjacentEqual'+name]=repeats(values)
        result['withContextEqual'+name]=[k-GUARD for k in repeats(seq)]
    return result


def save(image,path):
    buf = BytesIO()
    image.save(buf,format='JPEG',quality=94,subsampling=0)
    data = buf.getvalue()
    if not path.exists():
        with path.open('xb') as f:
            f.write(data)
    require(sha(path)==sha256(data).hexdigest(),('Preserve changed sheet',path))
    return sha256(data).hexdigest()


def inspect(media,video,key,cut,folder):
    from PIL import Image, ImageDraw, ImageChops, ImageStat
    n,base = len(cut['pts']),video.time_base
    x,y,w,h = cut['viewport']
    grids = dict(review=(18,112,112,n),wide=(3,512,288,12),detail=(3,375,375,12),edges=(6,288,162,24))
    pages = {k:Image.new('RGB',(cols*u,((total+cols-1)//cols)*(v+18)),'#101d30')
             for k,(cols,u,v,total) in grids.items()}
    def paste(k,slot,picture,label,colour='white'):
        cols,u,v,_ = grids[k]
        left,top = slot%cols*u,slot//cols*(v+18)
        pages[k].paste(picture.resize((u,v),Image.Resampling.LANCZOS),(left,top))
        ImageDraw.Draw(pages[k]).text((left+2,top+v+1),label,fill=colour)
    full,crop,context,deltas = [],[],[],[]
    previous = None
    media.seek(max(0,cut['before'][0]-int(1/base)),stream=video,backward=True)
    for j,frame in checked_frames(media.decode(video),cut,base):
        image = frame.to_image()
        require(image.mode=='RGB' and image.size==(1920,1080),'Decoded geometry changed')
        view = image.crop((x,y,x+w,y+h))
        a,b = [sha256(pic.tobytes()).hexdigest() for pic in (image,view)]
        small = image.convert('L').resize((96,54),Image.Resampling.BOX)
        if previous is not None:
            deltas.append([j,round(ImageStat.Stat(ImageChops.difference(previous,small)).mean[0],5)])
        previous = small
        inside = 0<=j<n
        t = float(frame.pts*base)
        label = f'{key} {j:+04}  PTS {frame.pts}  {t:.5f}s'
        if j in cut['edgeIndices']:
            paste('edges',cut['edgeIndices'].index(j),image,('IN  ' if inside else 'OUT  ')+label,
                  'white' if inside else '#ffcb73')
        if not inside:
            context.append(dict(local=j,pts=frame.pts,seconds=t,full=a,crop=b))
            continue
        full.append(a)
        crop.append(b)
        paste('review',j,view,f'{j:03}  {t:.4f}s')
        if j in cut['detailIndices']:
            slot = cut['detailIndices'].index(j)
            paste('wide',slot,image,label)
            paste('detail',slot,view,label)
    result = dict(cut,fullFrameHashes=full,pixels=crop,context=context,
                  fullLumaDelta96x54=deltas,**duplicates(full,crop,context))
    for k,flag in SHEETS:
        result[k]=f'{key}-{k}.jpg'
        result[flag]=save(pages[k],folder/result[k])
    return result


def verify(folder,identity,cuts):
    report = read(folder/'frames.json')
    shots = report['shots']
    require(all(report[k]==v for k,v in identity.items()) and set(shots)==set(cuts)
            and digest(shots)==report['shotsSha'],'Changed provenance')
    for key,cut in cuts.items():
        row = shots[key]
        require(all(row[k]==v for k,v in cut.items()),'Changed range or clock')
        full,crop,context = row['fullFrameHashes'],row['pixels'],row['context']
        n = len(cut['pts'])
        require(len(full)==len(crop)==n and [s['local'] for s in context]==[*range(-GUARD,0),*range(n,n+GUARD)]
                and [s['pts'] for s in context]==cut['before']+cut['after']
                and all(s['seconds']==float(s['pts']*Fraction(*identity['clock']['timeBase'])) for s in context)
                and all(re.fullmatch('[0-9a-f]{64}',v) for v in full+crop+[s[k] for s in context for k in ('full','crop')])
                and all(row[k]==v for k,v in duplicates(full,crop,context).items())
                and [j for j,_ in row['fullLumaDelta96x54']]==list(range(1-GUARD,n+GUARD)),
                'Missing pixels, boundary context or duplicate records')
        for name,hashed in SHEETS:
            require(row[name]==f'{key}-{name}.jpg' and sha(folder/row[name])==row[hashed],'Changed contact sheet')


def stream(media):
    video, = media.streams
    require(video.type=='video' and (video.width,video.height)==(1920,1080),'Expected one silent HD stream')
    return video


def run(n,extract=False):
    identity,requests = prepare(n)
    folder = Q/str(n)/('field-'+digest(identity)[:16])
    output = folder/'frames.json'
    for key,item in requests.items():
        print(n,key,item['start'],item['end'],item['viewport'],flush=True)
    if not extract:
        print('Metadata only. Planned report',output)
        return
    active(n)
    with reserve('field-windows-'+str(n)):
        import av
        active(n)
        require(prepare(n)==(identity,requests),'Changed while waiting')
        source = D/'game'/identity['clip']/'game.mp4'
        require(source.resolve().is_relative_to(D.resolve()) and folder.resolve().is_relative_to(Q.resolve())
                and sha(source)==identity['source'],'Unexpected source or storage')
        with av.open(str(source)) as media:
            video = stream(media)
            timing = clock([p.pts for p in media.demux(video) if p.size],video.time_base,video.start_time)
        cuts = {k:window(v,timing,identity['excluded']) for k,v in requests.items()}
        proof = dict(identity,clock=timing,sourceRehashed=True,decoded=True,
                     units='start <= PTS * timeBase < end. start and end are requested seconds.',
                     rgbHash='SHA256 of RGB24 native full frame and proposed crop before JPEG.',
                     duplicateIndex='Second of each adjacent identical RGB pair, indexed from first in-window frame.')
        if not output.exists():
            folder.mkdir(exist_ok=True,parents=True)
            with av.open(str(source)) as media:
                video = stream(media)
                require(video.time_base==Fraction(*timing['timeBase']),'Different decode time base')
                video.thread_count=2
                shots = {k:inspect(media,video,k,v,folder) for k,v in cuts.items()}
            active(n)
            require(prepare(n)==(identity,requests) and sha(source)==identity['source'],'Changed during decode')
            store(output,dict(proof,shots=shots,shotsSha=digest(shots)))
        verify(folder,proof,cuts)
    print(output,sha(output),flush=True)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('episode',type=int,choices=CLIPS)
    parser.add_argument('--extract',action='store_true')
    args = parser.parse_args()
    run(args.episode,args.extract)
