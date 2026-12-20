"""114, two same-PTS views. Default/check reads metadata only. Local review, no approvals."""
from fractions import Fraction
from hashlib import sha256
from io import BytesIO
import json
from math import hypot
from pathlib import Path
import sys

import scene_windows as field
from series import D,P,Q,W,guard,read,reserve,sha

REVIEW = P/'trials/114-field-review-v1.json'
REVIEW_SHA = 'db034fa2607fe58b69de2e24a6f23a13f7a1b7c085bac4c92487469bb723c591'
REPORT = Q/'114/field-8e5c02e50dd5fe47/frames.json'
REPORT_SHA = 'd0bd2a8c238a78052c3ddf7788486b8ae3dfdab53d473d4678f85b3532cf9d09'
METHOD = '504a5f72bfdb405d8c35fbde2f962dd1bd3e3a6a391d33f966fa1138762c225c'
SOURCE_SHA = '532f75e3ecf1bb6f2500e4b33c3ff49b39921f18f672e3d7a85de52c0af5e00b'
CLIP = '_S_tG_8bMTA'
SOURCE = D/'game'/CLIP/'game.mp4'
WORKER = W/'focus114-worker.json'
STOP = W/'remaining98.stop'
BASE = Fraction(1,90000)
CROSS = (960,540)  # screen centre, a conservative exclusion zone, not a detected object
CROP = (250,100)
PHONE = 375
ZOOM = (375,150)
SLOT = (375,417)
RADIUS = 16
CORE = {'G1':(32,112),'G2':(47,110)}
# Approximate search seeds only, read from the pinned 512x288 full views and
# square detail sheets. Never propagate a detection into another frame.
SEEDS = {
    'G1':{0:None,16:(285,750),32:(914,587),48:(914,587),64:(795,581),
          80:(811,577),96:(815,577),112:(813,580),128:(90,803),144:(738,724),
          160:(720,728),176:(614,741)},
    'G2':{0:(941,478),15:(963,514),31:(961,501),47:(961,495),62:(961,495),
          78:(961,495),94:(961,510),110:(961,510),125:(961,553),141:(952,518),
          157:(938,509),173:(960,522)},
}
EXTRA = {'G1':(40,56,72,104),'G2':(54,70,86,102)}
CUES = {'G1':[1,2],'G2':[38,39]}
RANGES = {'G1':(177,96117021,96648552),'G2':(174,100135035,100657557)}
FONT = Path('C:/Windows/Fonts/malgunbd.ttf')


def require(ok,why):
    if not ok:
        raise ValueError(why)


def indices(shot):
    return sorted([*SEEDS[shot],*EXTRA[shot]])


def framing(shot,j):
    require(shot in SEEDS and type(j)==int and j in indices(shot),'Not an inspected sampling index')
    a,b = CORE[shot]
    core = a<=j<=b
    hint = SEEDS[shot].get(j)
    if core:
        # Fixed framing within each comparison interval. Neither the UI nor
        # the apparent tip is moved into alignment by panning between samples.
        cx,cy = (884,563) if shot=='G1' else (960,519)
    elif shot=='G2':
        cx,cy = (950,510) if j==0 else (960,535)
    else:
        # G1+0 is context only. The line leaves the left edge of the picture.
        cx,cy = hint or (360,918)
    w,h = CROP
    x = max(0,min(1920-w,cx-w//2))
    y = max(0,min(1080-h,cy-h//2))
    return dict(local=j,region=[x,y,x+w,y+h],inspect=core,
                seed=list(hint) if hint else None,extra=j in EXTRA[shot])


def to_zoom(region,point):
    """Map source pixel centres to the isolated detail panel, never the wide image."""
    l,t,r,b = region
    x,y = point
    if not (l<=x<r and t<=y<b):
        return None
    return [round((x-l+.5)*ZOOM[0]/(r-l)-.5),round((y-t+.5)*ZOOM[1]/(b-t)-.5)]


def clearance(region,point):
    """Keep the open ring clear of the crosshair, rod, first-person hand and HUD."""
    x,y = point
    l,t,r,b = region
    pad = RADIUS+4
    if not (l+pad<=x<r-pad and t+pad<=y<b-pad):
        return 'detail-edge'
    if x+pad>=1360 or y+pad>=900 or x-pad<32 or y-pad<32:
        return 'player-or-HUD'
    if hypot(x-CROSS[0],y-CROSS[1])<=pad+14:
        return 'near-crosshair'
    return None


def proposal(spec,point):
    """No proposal outside the review window. Points are never scored as confirmed."""
    region = spec['region']
    note = 'context' if not spec['inspect'] else (
        'no-unique-tip' if point is None else clearance(region,point))
    return dict(provisional=True,confirmed=False,point=list(point) if point else None,
                crosshairGuide=to_zoom(region,CROSS),status=note or 'inspect-ring',
                ring=None if note else dict(center=to_zoom(region,point),radius=24,
                                            stroke=4,arc=[115,380],units='375x150 detail pixels'))


def find_tip(spec,rgb):
    """Heuristic proposal. Require a compact red patch with a light highlight
    and the dark line continuing below it. Ambiguous or absent evidence stays blank.
    rgb is a coordinate reader over a single untouched 1920x1080 RGB frame.
    """
    if not spec['inspect']:
        return None
    l,t,r,b = spec['region']
    hint = spec['seed']
    # The extra samples have no measured seed. Inspect the entire detail panel.
    if hint:
        x,y = hint
        l,t,r,b = max(l,x-24),max(t,y-24),min(r,x+25),min(b,y+25)
    red = set()
    for y in range(t,b):
        for x in range(l,r):
            a,g,c = rgb(x,y)
            if a>=95 and a-g>=34 and a-c>=28:
                red.add((x,y))
    if not 2<=len(red)<=180:
        return None
    hits = []
    while red:
        cluster = [red.pop()]
        for x,y in cluster:
            for i in range(x-1,x+2):
                for j in range(y-1,y+2):
                    if (i,j) in red:
                        red.remove((i,j))
                        cluster.append((i,j))
        if not 2<=len(cluster)<=120:
            continue
        xs,ys = zip(*cluster)
        if max(xs)-min(xs)>15 or max(ys)-min(ys)>15:
            continue
        x,y = round((min(xs)+max(xs))/2),round((min(ys)+max(ys))/2)
        light = sum(min(rgb(i,j))>=135 for j in range(y-7,y+8) for i in range(x-7,x+8))
        line = sum(any(max(rgb(i,j))<=78 for i in range(x-5,x+13)) for j in range(y+5,y+22))
        if 1<=light<=90 and line>=6:
            hits.append((x,y))
    return hits[0] if len(hits)==1 else None


def validate(record,review):
    require(record['n']==review['n']==114 and record['clip']==review['clip']==CLIP and
            record['source']==review['source']==SOURCE_SHA and record['method']==METHOD,
            'Unexpected episode or source')
    timing = record.get('clock')
    require(isinstance(timing,dict) and timing.get('timeBase')==[BASE.numerator,BASE.denominator]
            and all(type(t) is int for t in timing['timeBase']), 'Missing or invalid field time base')
    require(review['candidate']==REPORT.relative_to(Q).as_posix() and
            review['framesSha']==REPORT_SHA and review['clock']==timing['timeBase']
            and review['dimensions']==record['dimensions']==[1920,1080]
            and all(record[k]==review[k] for k in ('draft','evidence','credit')),
            'Wrong timing, dimensions or attribution')
    require(record['sourceRehashed'] and record['decoded'] and record['sourceAudio'] is False
            and review['localReviewOnly'] and
            not any(review[k] for k in ('selected','sourceAudio','publicUseConfirmed','humanApproved',
                                       'scriptLocked','finalVideo')),'Expected an unselected silent review')
    require(set(review['shots'])==set(record['shots'])==set(CUES),'Both candidates required')
    sheets = {}
    seen = set()
    for key in CUES:
        row,ref = record['shots'][key],review['shots'][key]
        n,first,stop = RANGES[key]
        require(ref['hold'] and not row['confirmed'] and row['cues']==ref['cues']==CUES[key]
                and row['viewport']==ref['viewport'] and ref['frames']==n==len(row['pts'])
                and ref['rangePts']==[row['startPts'],row['stopPts']]==[first,stop]
                and row['detailIndices']==ref['detailIndices']==list(SEEDS[key]),
                ('Candidate or frame geometry changed',key))
        require(row['pts']==list(range(first,stop,3003)) and row['pts'][-1]==row['lastPts']
                and len(row['fullFrameHashes'])==n and len(row['pixels'])==n
                and row['adjacentEqualFrames']==ref['duplicateFrames']==[],
                ('Uncertain frame identity',key))
        for p,h in zip(row['pts'],row['fullFrameHashes'],strict=True):
            require(p not in seen and h not in seen,'Repeated PTS or native RGB frame')
            seen.update((p,h))
        for name,hashed in field.SHEETS:
            sheets[row[name]]=row[hashed]
    require(sheets==review['sheets'],'Missing reviewed sheet hashes')


def prepare():
    """No source opening or decoding, no image processing, no write, no reservation."""
    require(__debug__ and sha(REVIEW)==REVIEW_SHA and sha(REPORT)==REPORT_SHA and
            sha(P/'scene_windows.py')==METHOD,'Pinned field inputs changed')
    field.active(114)
    identity,requests = field.prepare(114)
    record,review = read(REPORT),read(REVIEW)
    validate(record,review)
    timing = record['clock']
    cuts = {k:field.window(v,timing,identity['excluded']) for k,v in requests.items()}
    # field.prepare predates demux. Verify context seconds on the pinned packet clock.
    field.verify(REPORT.parent,dict(identity,clock=timing),cuts)
    require(SOURCE.is_file() and SOURCE.resolve()==SOURCE and SOURCE.stat().st_size==537807789,
            'Unexpected source path or byte count')
    require(REPORT.parent.resolve()==REPORT.parent and (Q/'114').resolve()==Q/'114','Redirected review directory')
    spec = dict(n=114,clip=CLIP,review=REVIEW_SHA,report=REPORT_SHA,source=SOURCE_SHA,
                draft=record['draft'],evidence=record['evidence'],manifest=record['manifest'],
                method=METHOD,driver=sha(Path(__file__)),font=sha(FONT),
                credit=record['credit'],timeBase=timing['timeBase'],sourceAudio=False,
                views={k:[framing(k,j) for j in indices(k)] for k in CUES})
    return field.digest(spec),spec,record


def destination(key):
    return Q/'114'/('focus114-'+key[:16])


def check():
    key,spec,_ = prepare()
    print('Metadata only, media SHA checked inside reservation. Input SHA',key)
    print('Per shot', {k:len(v) for k,v in spec['views'].items()},destination(key))
    return key


def write_new(path,data):
    with path.open('xb') as f:
        f.write(data)
    digest = sha256(data).hexdigest()
    require(sha(path)==digest,('Changed output',path))
    return digest


def json_bytes(obj):
    return (json.dumps(obj,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode('utf8')


def digest_rgb(image):
    return sha256(image.tobytes()).hexdigest()


def rgb_images(frames,cut):
    """Enforce the saved display sequence, including the six neighbours on both ends."""
    total = len(cut['pts'])
    x,y,w,h = cut['viewport']
    outer = {item['local']:item for item in cut['context']}
    for j,frame in field.checked_frames(frames,cut,BASE):
        require(not STOP.exists(),'Stop requested')
        image = frame.to_image()
        require(image.mode=='RGB' and image.size==(1920,1080),'Expected full silent RGB frame')
        if 0<=j<total:
            full,crop = cut['fullFrameHashes'][j],cut['pixels'][j]
        else:
            full,crop = outer[j]['full'],outer[j]['crop']
        require(digest_rgb(image)==full and digest_rgb(image.crop((x,y,x+w,y+h)))==crop,
                ('Decoded RGB no longer matches the prior full image and viewport',j))
        if 0<=j<total:
            yield j,frame.pts,image


def make_slot(image,spec):
    from PIL import Image,ImageDraw
    box = spec['region']
    region = image.crop(box)
    pixels = image.load()
    proposed = proposal(spec,find_tip(spec,lambda x,y:pixels[x,y]))
    # Letterbox the entire source, including the original HUD and the player's
    # foreground. Nothing is drawn on this upper view or the clean inset.
    wide = image.resize((PHONE,211),Image.Resampling.LANCZOS)
    zoom = region.resize(ZOOM,Image.Resampling.NEAREST)
    tile = Image.new('RGB',(PHONE,PHONE),'#0b1927')
    tile.paste(wide,(0,0))
    tile.paste(zoom,(0,225))
    marked = tile.copy()
    if proposed['ring']:
        ring = proposed['ring']
        x,y = ring['center']
        y += 225
        radius = ring['radius']
        pen = ImageDraw.Draw(marked)
        start,end = ring['arc']
        # The opening points down toward the line. The central 38 px remain clear.
        for pad,width,colour in ((1,6,'#152033'),(0,ring['stroke'],'#ffe26c')):
            r = radius+pad
            pen.arc((x-r,y-r,x+r,y+r),start,end,fill=colour,width=width)
    return tile,marked,dict(spec,proposal=proposed,regionRgb=digest_rgb(region),
                            wideRgb=digest_rgb(wide),zoomRgb=digest_rgb(zoom),
                            cleanTileRgb=digest_rgb(tile),candidateTileRgb=digest_rgb(marked))


def make_pages(key,cut,specs,frames,folder):
    from PIL import Image,ImageDraw,ImageFont
    require(len(specs)==16 and [s['local'] for s in specs]==indices(key),'Unexpected page sequence')
    font = ImageFont.truetype(str(FONT),14)
    pages = {name:Image.new('RGB',(4*SLOT[0],4*SLOT[1]),'#0b1927') for name in ('clean','candidate')}
    requested = {s['local']:s for s in specs}
    samples = []
    count = 0
    for j,pts,image in rgb_images(frames,cut):
        require(j==count and cut['pts'][j]==pts,'Unexpected PTS index')
        count += 1
        if j not in requested:
            continue
        a,b,sample = make_slot(image,requested[j])
        slot = len(samples)
        x,y = (slot%4)*SLOT[0],(slot//4)*SLOT[1]
        sample.update(slot=slot,globalIndex=cut['firstFrame']+j,pts=pts,
                      seconds=float(pts*BASE),nativeRgb=cut['fullFrameHashes'][j],
                      tile=[x,y,PHONE,PHONE])
        samples.append(sample)
        for name,pic in (('clean',a),('candidate',b)):
            page = pages[name]
            page.paste(pic,(x,y))
            draw = ImageDraw.Draw(page)
            labels = [f"{key}  +{j:03}    PTS {pts}    {float(pts*BASE):.4f}s",
                      f"{name}    {sample['proposal']['status'] if name=='candidate' else 'full view / same-frame detail'}"]
            for line,label in enumerate(labels):
                require(font.getlength(label)<SLOT[0]-8,'Label outside its own footer')
                draw.text((x+4,y+375+line*19),label,font=font,fill='#e8f2fc')
    require(count==len(cut['pts']) and [r['local'] for r in samples]==indices(key),
            'Incomplete focus sequence')
    hashes = {}
    for name,page in pages.items():
        data = BytesIO()
        page.save(data,format='PNG',compress_level=3)
        path = folder/f'{key}-{name}.png'
        hashes[path.name] = write_new(path,data.getvalue())
    return dict(verifiedFrames=count,verifiedContext=len(cut['context']),cues=cut['cues'],
                startPts=cut['startPts'],stopPts=cut['stopPts'],samples=samples,sheets=hashes)


def decode(spec,record,folder):
    # Software decode only. Recheck every packet time and all previous full/crop
    # RGB hashes before treating the two sets of contact sheets as a valid study.
    import av
    with av.open(str(SOURCE)) as media:
        video = field.stream(media)
        measured = field.clock([p.pts for p in media.demux(video) if p.size],
                               video.time_base,video.start_time)
        require(measured==record['clock'],'Changed demux clock')
    result = {}
    with av.open(str(SOURCE)) as media:
        video = field.stream(media)
        require(video.time_base==BASE and video.start_time==record['clock']['streamStartPts'],
                'Unexpected decoder time base')
        video.thread_count = 1
        for name in CUES:
            cut = record['shots'][name]
            media.seek(max(0,cut['before'][0]-int(1/BASE)),stream=video,backward=True)
            result[name] = make_pages(name,cut,spec['views'][name],media.decode(video),folder)
    return result


def extract(key):
    require(__debug__ and isinstance(key,str) and len(key)==64 and
            all(c in '0123456789abcdef' for c in key),'Use the full SHA printed by check')
    approved,spec,record = prepare()
    require(key==approved,'Input SHA changed. Inspect the read-only check first')
    folder = destination(key)
    require(not STOP.exists() and not folder.exists(),'Stopped or existing output. Preserve previous work')
    worker = guard().SingleWorker(path=WORKER)
    worker.acquire()
    try:
        with reserve('focus114-sheets'):
            require(not STOP.exists() and not folder.exists() and prepare()==(key,spec,record),
                    'Inputs or output changed while waiting')
            require(sha(SOURCE)==SOURCE_SHA,'Source bytes differ from the approved field input')
            folder.mkdir(exist_ok=False)
            write_new(folder/'attempt.json',json_bytes(dict(inputSha=key,inputs=spec)))
            shots = decode(spec,record,folder)
            require(not STOP.exists() and prepare()==(key,spec,record) and sha(SOURCE)==SOURCE_SHA,
                    'Source or provenance changed during decoding')
            for shot in shots.values():
                require(all(sha(folder/name)==value for name,value in shot['sheets'].items()),
                        'Changed page before report')
            report = dict(inputSha=key,inputs=spec,sourceRehashed=True,decoded=True,
                          sourceAudio=False,fullFrame=[1920,1080],timeBase=[1,90000],shots=shots,
                          units='Native XY, top left. Half-open crop. Zero-based indices. Stop PTS excluded.',
                          layout=dict(phone=375,wide=[0,0,375,211],detail=[0,225,375,150],
                                      slot=list(SLOT),columns=4,zoom='nearest',wideFilter='Lanczos'),
                          crosshairAssumed=list(CROSS),hudPreservedInFullView=True,
                          limitations=['Search seeds and centre guide are provisional. Compare the clean view.',
                                       'Inspect the line end and HUD separately. No claim about bites or depth.',
                                       'Only selected instants are shown. No inference about game internals.'],
                          selected=False,confirmed=False,humanApproved=False,localReviewOnly=True,
                          continuousPlayback=False,publicUseConfirmed=False,uploaded=False,finalVideo=False)
            path = folder/'focus.json'
            print(path,write_new(path,json_bytes(report)))
            return path
    finally:
        worker.close()


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    if args in ([],['check']):
        return check()
    if len(args)==2 and args[0]=='--extract':
        return extract(args[1])
    raise SystemExit('Use check or --extract <64-character input SHA from check>')


if __name__=='__main__':
    main()
