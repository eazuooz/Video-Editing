"""Replace the prompt-covered terminal, reusing the five other inspected shots."""
import hashlib
import av
from PIL import Image, ImageDraw
from series import P,Q,D,read,store,sha,reserve
from select088 import check_windows,emit


def choose():
    k=Q/'088'
    prior=k/'contact-beb5e994ed136b61/frames.json'
    assert sha(prior)=='a718d2cf447af1067e5448ba8983a6256053b959b0cc6d7d3fbff7e1fd32fbd7'
    first=read(prior)
    assert sha(P/'select088.py')==first['method']
    study=P/'trials/088-game-study-v2.json'
    update=read(study)
    previous=P/'trials/088-game-study.json'
    assert sha(previous)==first['survey']==update['original']
    source=update['source']
    file=D/'game'/source['id']/source['name']
    assert sha(file)==source['sha256']==first['source']
    assert sha(P/'swing088.py')==first['model']==update['model']
    indices=[n for cut in update['studyWindows']for n in range(cut['first'],cut['stop'])]
    assert len(indices)==len(set(indices))==984
    check_windows(read(P/'trials/088-scout.json'),indices)
    key=sha(P/'refine088.py')
    root=k/('contact-'+key[:16])
    output=root/'frames.json'
    if output.exists():
        assert read(output)['method']==key and read(output)['survey']==sha(study)
        print(output,sha(output))
        return
    chosen={}
    with reserve('replace-G3-088'),av.open(str(file)) as video:
        root.mkdir(exist_ok=True)
        for cut,old in zip(update['studyWindows'],read(previous)['studyWindows'],strict=True):
            g=cut['shot']
            shot=first['shots'][g]
            if g!='G3':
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
            assert (cut['first'],cut['stop'])==(12324,12492)
            stamps=[i*256 for i in range(cut['first'],cut['stop'])]
            assert set(stamps).isdisjoint(shot['pts'])
            stream,=video.streams
            assert str(stream.time_base)=='1/15360'
            stream.thread_count=2
            video.seek(stamps[0],stream=stream)
            marks=list(range(7,168,14))
            thumb=Image.new('RGB',(1296,1512))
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
                    pen.text((x*360+6,y*384+363),f'G3 {frame.pts}/15360 +{j}')
                    wide.paste(pic.resize((512,288),Image.Resampling.LANCZOS),(x*512,y*288))
                if len(raw)==168:break
            assert len(raw)==168
            chosen[g]=dict(wide='G3-wide.jpg',wideSha=emit(wide,root/'G3-wide.jpg'),pts=stamps,pixels=pixels,
                           review='G3.jpg',sheet=emit(thumb,root/'G3.jpg'),viewport=[420,0,1080,1080],fullFrameHashes=raw,
                           detail='G3-detail.jpg',detailSha=emit(detail,root/'G3-detail.jpg'),detailIndices=marks,
                           firstFrame=cut['first'],endExclusive=cut['stop'],notes=cut['observed'])
    assert len({t for q in chosen.values()for t in q['pts']})==984
    store(output,dict(first,method=key,survey=sha(study),prior=sha(prior),shots=chosen))
    print(output,sha(output))


if __name__=='__main__':choose()
