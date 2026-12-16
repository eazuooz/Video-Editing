"""Replace G5 to exclude interaction text, retaining the other frames."""
from select090 import check_windows,emit
import hashlib
import io
import sys
import av
from PIL import Image,ImageDraw
from series import P,D,Q,read,sha,reserve,store
from fractions import Fraction


def examine(n):
    k=f'{n:03}'
    survey=P/f'trials/{k}-game-study-v2.json'
    assert n==90 and sha(survey)=='e11c0547d2a47254417a256731de5daac2967626ad31ddc1066c6c42b92f8b43'
    data=read(survey)
    all_frames=[j for item in data['studyWindows'] for j in range(item['first'],item['stop'])]
    assert len(all_frames)==len(set(all_frames))==984
    base=Q/k
    overview=base/data['overview']
    assert sha(overview)==data['survey']
    pages=read(overview)
    assert all(sha(overview.parent/name)==v['sha256'] for name,v in pages['pages'].items())
    assert sha(P/'motion090.py')==pages['driver']
    assert sha(P/'test_wind090.py')==data['mechanism']
    assert sha(P/f'trials/{k}-reference-listening.json')==data['reference']
    assert sha(P/'wind090.py')==data['model']
    assert sha(P/data['motionPath'])==data['motion']
    source=data['source']
    folder=D/'game'/source['id']
    file=folder/source['name']
    assert sha(folder/'evidence.json')==data['media'] and sha(file)==source['sha256']==pages['source']
    lead=P/'trials/090-scout.json'
    assert sha(lead)==data['candidate']
    meta=read(lead)
    assert pages['draft']==sha(lead) and pages['survey']==meta['pages']
    assert meta['id']==source['id'] and list(v['rangeSeconds']for v in pages['pages'].values())==meta['observe']
    check_windows(meta,all_frames)
    method=sha(P/'river090.py')
    root=base/('contact-'+method[:16])
    identity=dict(source=source['sha256'],survey=sha(survey),method=method,model=data['model'],scale=data['scale'])
    output=root/'frames.json'
    if output.exists():
        record=read(output)
        assert all(record[key]==v for key,v in identity.items())
        for shot in record['shots'].values():
            assert sha(root/shot['wide'])==shot['wideSha']
            assert sha(root/shot['review'])==shot['sheet'] and sha(root/shot['detail'])==shot['detailSha']
        print(output,sha(output))
        return
    previous=base/'contact-bdca8708a944772e/frames.json'
    assert sha(previous)=='4ebfb15c9ac3e4ac70352da6e5a9d19c296509fdf9bdc1172f07f9f3f39df569'
    original=read(previous)
    assert sha(P/'select090.py')==original['method']
    assert sha(P/'trials/090-game-study.json')==data['original']==original['survey']
    assert original['source']==identity['source']
    review=read(P/'trials/090-focus-v1.json')
    assert sha(P/'trials/090-focus-v1.json')==data['check']
    assert sha(base/'focus-cc038e55cda8b697/report.json')==review['proof']
    shots={};scale=data['scale']
    with reserve('observations-'+k),av.open(str(file)) as movie:
        root.mkdir(exist_ok=True)
        stream,=movie.streams
        assert stream.type=='video' and stream.time_base==Fraction(1,15360)
        assert (stream.width,stream.height,scale)==(1920,1080,15360)
        clock=dict(scale=scale,step=256,start=stream.start_time,duration=stream.duration,rate=str(stream.average_rate))
        assert clock==data['clock'] and clock['start']==0 and Fraction(clock['rate'])==60 and stream.base_rate==60
        timeline=range(0,stream.duration,256)
        assert len(timeline)==37634
        stream.thread_count=2
        for window in data['studyWindows']:
            name=window['shot']
            stamps=list(timeline[window['first']:window['stop']])
            assert len(stamps)==len(set(stamps))=={'G1': 180, 'G2': 180, 'G3': 168, 'G4': 144, 'G5': 156, 'G6': 156}[name]
            if name!='G5':
                cut=original['shots'][name]
                assert stamps==cut['pts']
                for label,pin in [('wide','wideSha'),('detail','detailSha'),('review','sheet')]:
                    ref=previous.parent/cut[label]
                    target=root/ref.name
                    assert sha(ref)==cut[pin]
                    if not target.exists():
                        with target.open('xb')as f:f.write(ref.read_bytes())
                    assert sha(target)==cut[pin]
                shots[name]=dict(cut,notes=window['observed'])
                continue
            assert window['first']==18963 and window['stop']==19119
            marks=[(2*i+1)*len(stamps)//24 for i in range(12)]
            thumb=Image.new('RGB',(12*108,(len(stamps)//12)*108))
            detail=Image.new('RGB',(3*360,4*384),'#142235')
            wide=Image.new('RGB',(3*512,4*288))
            pen=ImageDraw.Draw(detail)
            movie.seek(stamps[0],stream=stream)
            raw=[];pixels=[];times=[];samples=[]
            for frame in movie.decode(stream):
                if frame.pts<stamps[0]:continue
                j=len(times)
                assert stamps[j]==frame.pts
                full=frame.to_image()
                raw.append(hashlib.sha256(full.tobytes()).hexdigest())
                view=full.crop((420,0,1500,1080))
                pixels.append(hashlib.sha256(view.tobytes()).hexdigest())
                times.append(frame.pts)
                thumb.paste(view.resize((108,108),Image.Resampling.BILINEAR),(108*(j%12),108*(j//12)))
                if j in marks:
                    a=marks.index(j);x,y=360*(a%3),384*(a//3)
                    detail.paste(view.resize((360,360),Image.Resampling.LANCZOS),(x,y))
                    pen.text((x+6,y+363),f'{name}  {frame.pts}/{scale}  +{j}')
                    wide.paste(full.resize((512,288),Image.Resampling.LANCZOS),((a%3)*512,(a//3)*288))
                    samples.append(j)
                if j==len(stamps)-1:break
            assert times==stamps and len(samples)==12
            page=root/(name+'.jpg')
            pick=root/(name+'-detail.jpg')
            whole=root/(name+'-wide.jpg')
            shots[name]=dict(wide=whole.name,wideSha=emit(wide,whole),pts=times,pixels=pixels,review=page.name,sheet=emit(thumb,page),viewport=[420,0,1080,1080],
                             fullFrameHashes=raw,detail=pick.name,detailSha=emit(detail,pick),detailIndices=samples,
                             firstFrame=window['first'],endExclusive=window['stop'],notes=window['observed'])
            print(name,len(times),len(set(pixels)),times[0],times[-1])
        assert len(set(t for shot in shots.values() for t in shot['pts']))==984
        store(output,dict(**identity,shots=shots,selected=False,publicApproval=False))
        print(output,sha(output))


if __name__=='__main__':examine(int(sys.argv[1]))
