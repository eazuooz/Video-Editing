"""Read both 130 masters and check every decoded frame against its own expected state."""
from contextlib import ExitStack
from pathlib import Path
import sys
import av
import numpy as np
from PIL import Image,ImageDraw
import catalog_decode as check
import mixed130
import encode130 as encoder
from encode130 import a,edit,P,read,sha,digest,require
from series import source,v3
from verify103_terms import check_clock,check_ink,keep,mae,picture

PIN='74bb7027051dde7707c32308ab44ca1f5627b1ba7c2a0cc96d6317d389ca2f2d'
COPY=P/'trials/130-copy-v1.json'
BASE='19878db0caae105041a258b9442c6bf2162b34248540abcf74e9b744928ac864'
COVER=6942


def metadata(j):
    doc=read(COPY)
    require(sha(COPY)==BASE and doc['n']==130 and doc['plan']==j['plan'] and
            doc['reference']=='B84' and doc['localReviewOnly'] and
            not any(doc[k] for k in ('approved','uploaded','publicUseConfirmed')) and
            doc['gameSource']==a.rush130.SOURCE and doc['gameEvidence']==a.rush130.EVIDENCE and
            doc['observation']==a.rush130.INSPECTED and doc['music']==sha(edit.M),'Wrong game credit')
    for lang in ['ko','en']:
        t=doc[lang]['title']
        desc=doc[lang]['description']
        require(sha(v3/'output/01'/f'description.{lang}.txt')==doc['template'][lang] and
                len(t)<=100 and t.count('#')==5 and 'VoxCPM2' in desc and 'No Copyright Gameplay' in desc and
                source('B84')['url'] in desc and 'https://www.youtube.com/watch?v=Igctvn6Lfks' in desc and
                desc.endswith('Nimbus — Eveningland / YouTube Audio Library\nhttps://www.youtube.com/watch?v=ZOc84gXN-lg'),
                'Check copy '+lang)
    require(doc['ko']['title'].startswith(' '.join(a.compose130.TITLE)+' #'),'Wrong heading')
    for window in doc['edits']:
        times=[p for c in j['cues'] if c['shot']==window['shot'] for p in c['sourcePts']]
        require(times==list(range(window['firstPts'],window['endPts'],256)),'Different game window')
    return doc


def extras(d,j,doc,frame):
    require(j['cues'][-1]['sourcePts'][0]==8086784 and j['shots'][-1]['anchorFrame']==COVER and
            frame is not None and frame.size==(984,984),'Wrong cover frame')
    cover=Image.new('RGB',(1080,1920),'black')
    cover.paste(frame,(48,758))
    draw=ImageDraw.Draw(cover)
    for line,y,size,color in zip(a.compose130.TITLE,(582,690),(60,51),(edit.white,edit.gold),strict=True):
        require(edit.text(draw,540,y,line,size,color,875)>=40,'Check the lowered title')
    path=d/'cover.jpg'
    files={path.name:picture(path,cover,quality=97,subsampling=0)}
    with Image.open(path) as saved:
        require(saved.size==cover.size and mae(np.asarray(saved),np.asarray(cover))<5,'Wrong cover')
    for lang in ('ko','en'):
        for field in ('title','description'):
            path=d/f'{field}.{lang}.txt'
            keep(path,(doc[lang][field]+'\n').encode())
            files[path.name]=sha(path)
    return files


def sound(media,d,j):
    master=mixed130.decode(media/'master.m4a',j['samples48'])
    for variant in edit.VARIANTS:
        require(mixed130.decode(d/(variant+'.mp4'),j['samples48'])==master,'Decoded narration differs')
    return dict(samples48=j['samples48'],decodedSamples48=master[1],mono24=digest(master[0]))


def compare(full,stack,c,burned):
    square=full[396:1380,48:1032]
    ref=stack[396:1380,48:1032]
    game='sourcePts' in c
    result=check.check_frame(full,stack,burned,c['id'] in a.compose130.REACTIONS,ref,None,(),game)
    if not game:
        # Top and bottom label regions are 150 pixels in the original 1080 square.
        for v in (slice(0,137),slice(847,984)):
            check_ink(square[v],ref[v])
        # Catch changes to small points, markers, the center ruler and result marks.
        check_ink(square[137:847:2,::2],ref[137:847:2,::2])
    return result


def decode(b):
    pin,meta,j,rows,pcm,q,media,d=b
    samples=encoder.inspect(b)
    with ExitStack() as ctx:
        reel,video=ctx.enter_context(a.editor(j,rows))
        streams={k:check.stream_frames(ctx.enter_context(av.open(str(d/(k+'.mp4')))),j['frames'])
                 for k in edit.VARIANTS}
        previous=None
        cover=None
        images={}
        records={}
        for n,c,stack in encoder.stacks(j,rows,reel,samples):
            if previous is not stack:
                data=np.asarray(stack)
                previous=stack
            if n%300==0:
                a.owned('decode-130')
                print('Check',n,'cue',c['id'],flush=True)
            on=c['captionStart']<=n<c['captionEnd']
            rec=records.setdefault(str(c['id']),dict(first=n,count=0,visible=0,clean={},captioned={}))
            rec['count']+=1
            rec['visible']+=int(on)
            for name,stream in streams.items():
                f=next(stream,None)
                require(f is not None,'Early end')
                check_clock(f,n)
                full=f.reformat(format='rgb24',src_colorspace='ITU709').to_ndarray()
                try:
                    stats=compare(full,data,c,name=='captioned' and on)
                except ValueError as err:
                    raise ValueError((name,n,c['id'],str(err))) from err
                for key,v in stats.items():
                    choose=min if key=='correlation' else max
                    old=rec[name].get(key,[v,n])
                    rec[name][key]=choose(old,[v,n])
                if n==COVER and name=='clean':
                    cover=Image.fromarray(full[396:1380,48:1032].copy())
                if name=='captioned' and n in samples:
                    im=Image.fromarray(full)
                    for size,view in [('full',im),('phone',im.resize((375,667),Image.Resampling.LANCZOS))]:
                        file=q/f'decoded-{size}-{n:04}.jpg'
                        images[file.name]=picture(file,view,quality=94,subsampling=0)
        require(all(next(s,None) is None for s in streams.values()) and len(images)==2*len(samples)
                and len(video.seen)==j['gameFrames'] and cover is not None,'Wrong sample coverage')
        for c in j['cues']:
            r=records[str(c['id'])]
            require(r['first']==c['start'] and r['count']==c['count'] and
                    r['visible']==c['captionEnd']-c['captionStart'],'Bad caption clock')
    return records,images,cover


def run(b):
    pin,meta,j,rows,pcm,q,media,d=b
    rec=encoder.checked(b)
    doc=metadata(j)
    require(sha(q/'encoded.json')==PIN and not (q/'decoded.json').exists(),'Inspect completed work')
    with a.resource('decode-130'):
        audio=sound(media,d,j)
        print('Sound',audio,flush=True)
        checks,images,panel=decode(b)
        files=dict(rec['files'],**extras(d,j,doc,panel))
        require(encoder.checked(b)==rec and sha(q/'encoded.json')==PIN and metadata(j)==doc and
                set(f.name for f in d.iterdir())==set(files) and all(sha(d/k)==v for k,v in files.items())
                and all(sha(q/k)==v for k,v in images.items()),'Changes during decoding')
        edit.once(q/'decoded.json',dict(n=130,encoded=PIN,plan=j['plan'],frames=j['frames'],samples48=j['samples48'],
            subtitles=sha(q/'final-subtitles.json'),english=sha(q/'final-english.json'),verifier=sha(Path(__file__)),
            coverage=dict(game=j['gameFrames'],unity=j['engineFrames'],sourceAudio=False),files=files,
            checks=checks,images=images,copy=BASE,audio=audio,cover=dict(frame=COVER,pts=8086784,scale='1/15360'),
            decodedListening=False,fullPlayback=False,localReviewOnly=True,publicUseConfirmed=False,
            humanApproved=False,registered=False))
        print('Decoded',sha(q/'decoded.json'),flush=True)


if __name__=='__main__':
    bundle=a.inputs()
    if len(sys.argv)==1:
        print(metadata(bundle[2])['ko']['title'],encoder.checked(bundle)['frames'],sha(bundle[5]/'encoded.json'))
    else:
        require(sys.argv[1:]==['--once',PIN],'Verify the encoded pair')
        run(bundle)
