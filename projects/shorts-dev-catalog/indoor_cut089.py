"""Replace the subtitled indoor shot, preserving the other five game cuts."""
import hashlib
import av
from PIL import Image, ImageDraw
from series import P,Q,D,read,store,sha,reserve
from select089 import check_windows,emit


def choose():
    k=Q/'089'
    prior=k/'contact-daaeca3533da8f60/frames.json'
    assert sha(prior)=='1091af97021e0797777ac1c606c1c03dc20c6491c850f3961f7f74d13e0f9dae'
    first=read(prior)
    assert sha(P/'select089.py')==first['method']
    study=P/'trials/089-game-study-v3.json'
    update=read(study)
    previous=P/'trials/089-game-study.json'
    assert sha(previous)==first['survey']==update['original']
    source=update['source']
    file=D/'game'/source['id']/source['name']
    assert sha(file)==source['sha256']==first['source']
    assert sha(P/'mist089.py')==first['model']==update['model']
    indices=[n for cut in update['studyWindows']for n in range(cut['first'],cut['stop'])]
    assert len(indices)==len(set(indices))==948
    check_windows(read(P/'trials/089-scout.json'),indices)
    key=sha(P/'indoor_cut089.py')
    interior=k/'indoors-a4d4e19065808d5e/spots.json'
    assert sha(interior)==update['interior'] and sha(P/'interior089.py')==update['reader']
    assert sha(P/'refine089.py')==update['trialReader']
    root=k/('contact-'+key[:16])
    output=root/'frames.json'
    if output.exists():
        assert read(output)['method']==key and read(output)['survey']==sha(study)
        print(output,sha(output))
        return
    chosen={}
    with reserve('replace-G6-089'),av.open(str(file)) as video:
        root.mkdir(exist_ok=True)
        for cut,old in zip(update['studyWindows'],read(previous)['studyWindows'],strict=True):
            g=cut['shot']
            shot=first['shots'][g]
            if g!='G6':
                assert cut==old
                for name,pin in [('wide','wideSha'),('detail','detailSha'),('review','sheet')]:
                    data=(prior.parent/shot[name]).read_bytes()
                    assert hashlib.sha256(data).hexdigest()==shot[pin]
                    path=root/shot[name]
                    if not path.exists():
                        with path.open('xb')as f:f.write(data)
                    assert sha(path)==shot[pin]
                chosen[g]=shot
                continue
            assert (cut['first'],cut['stop'])==(51033,51153)
            stamps=[i*1001 for i in range(cut['first'],cut['stop'])]
            # The new shot starts at the clean end of the rejected candidate.
            overlap=sorted(set(stamps).intersection(shot['pts']))
            assert overlap==shot['pts'][-26:]==stamps[:26]
            stream,=video.streams
            assert str(stream.time_base)=='1/60000'
            stream.thread_count=2
            video.seek(stamps[0],stream=stream)
            marks=list(range(5,120,10))
            thumb=Image.new('RGB',(1296,1080))
            wide=Image.new('RGB',(1536,1152))
            detail=Image.new('RGB',(1080,1536),'#142235')
            pen=ImageDraw.Draw(detail)
            raw=[];pixels=[]
            for frame in video.decode(stream):
                if frame.pts<stamps[0]:continue
                j=len(raw)
                assert frame.pts==stamps[j]
                pic=frame.to_image()
                assert pic.size==(1920,1080)
                view=pic.crop((420,0,1500,1080))
                raw.append(hashlib.sha256(pic.tobytes()).hexdigest())
                pixels.append(hashlib.sha256(view.tobytes()).hexdigest())
                thumb.paste(view.resize((108,108),Image.Resampling.BILINEAR),(108*(j%12),108*(j//12)))
                if j in marks:
                    i=marks.index(j);x,y=i%3,i//3
                    detail.paste(view.resize((360,360),Image.Resampling.LANCZOS),(x*360,y*384))
                    pen.text((x*360+6,y*384+363),f'G6 {frame.pts}/60000 +{j}')
                    wide.paste(pic.resize((512,288),Image.Resampling.LANCZOS),(x*512,y*288))
                if len(raw)==120:break
            assert len(raw)==120
            assert raw[:26]==shot['fullFrameHashes'][-26:] and pixels[:26]==shot['pixels'][-26:]
            assert pixels==[v['px'] for v in read(interior)['frames'][:120]]
            chosen[g]=dict(wide='G6-wide.jpg',wideSha=emit(wide,root/'G6-wide.jpg'),pts=stamps,pixels=pixels,
                           review='G6.jpg',sheet=emit(thumb,root/'G6.jpg'),viewport=[420,0,1080,1080],fullFrameHashes=raw,
                           detail='G6-detail.jpg',detailSha=emit(detail,root/'G6-detail.jpg'),detailIndices=marks,
                           firstFrame=cut['first'],endExclusive=cut['stop'],notes=cut['observed'])
    assert len({t for q in chosen.values()for t in q['pts']})==948
    assert len({x for q in chosen.values()for x in q["pixels"]})==948
    store(output,dict(first,method=key,survey=sha(study),prior=sha(prior),shots=chosen))
    print(output,sha(output))


if __name__=='__main__':choose()
