"""Check exact PTS, native RGB and close-up viability of 068 game inserts."""
import hashlib
import io
import sys
import av
from PIL import Image,ImageDraw
from series import P,D,Q,read,sha,reserve,store
from overview068 import cadence


def expected(index, scale):
    # Avoid float seeks for the millisecond time base.
    assert index>=0 and scale in (1000,15360)
    return (index*scale+30)//60


def emit(sheet,path):
    buf=io.BytesIO()
    sheet.save(buf,format='JPEG',quality=95)
    if not path.exists():
        with path.open('xb') as out:out.write(buf.getvalue())
    assert sha(path)==hashlib.sha256(buf.getvalue()).hexdigest()
    return sha(path)


def examine(n):
    k=f'{n:03}'
    survey=P/f'trials/{k}-game-study.json'
    assert n==68 and sha(survey)=='f75ceceef7710fdef6db911878910699529a94fce18c4c42341aa2ce64bddb2d'
    data=read(survey)
    base=Q/k
    overview=base/data['overview']
    assert sha(overview)==data['survey']
    pages=read(overview)
    assert all(sha(overview.parent/name)==v for name,v in pages['pages'].items())
    assert sha(P/'overview068.py')==pages['method']
    assert sha(P/f'drafts/{k}-mechanism-study.json')==data['mechanism']
    assert sha(P/f'trials/{k}-reference-listening.json')==data['reference']
    assert sha(P/'festival068.py')==data['model']
    source=data['source']
    folder=D/'game'/source['id']
    file=folder/source['name']
    assert sha(folder/'evidence.json')==data['media'] and sha(file)==source['sha256']==pages['source']
    assert not any(int(p.stem)<n and read(p).get('clip')==source['id'] for p in (P/'plans').glob('*.json') if p.stem.isdigit())
    method=sha(P/'selection068.py')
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
    first=base/'contact-463c1587c9d8406b/frames.json'
    assert sha(first)=='e59737e5e0e7a20ccabba6e49fe53952d04756a2d0faa583a65f1ac2c6d03a30'
    old=read(first)
    assert all(old[key]==v for key,v in identity.items() if key!='method')
    assert old['method']==sha(P/'select068.py')
    shots=old['shots']
    scale=data['scale']
    # G2 opened a shop on top of the balloons. Move only G2 to the next clean run.
    aim=data['studyWindows'][1]
    assert aim['shot']=='G2' and aim['first']==3900
    aim.update(first=4080,stop=4440,observed='간격이 벌어지는 풍선이 사라진 뒤에 다시 붉은 줄이 들어온다.')
    identity.update(firstContact=sha(first),moved='G2')
    with reserve('observations-'+k),av.open(str(file)) as movie:
        root.mkdir(exist_ok=True)
        assert cadence(file)==pages['clock']
        stream,=movie.streams
        assert stream.time_base.denominator==scale and stream.type=='video'
        stream.thread_count=2
        for window in data['studyWindows']:
            if window['shot']!='G2':
                shot=shots[window['shot']]
                for role,pin in [('wide','wideSha'),('review','sheet'),('detail','detailSha')]:
                    f=first.parent/shot[role]
                    assert sha(f)==shot[pin]
                    dst=root/f.name
                    if not dst.exists():
                        with dst.open('xb') as w:w.write(f.read_bytes())
                    assert sha(dst)==shot[pin]
                continue
            name=window['shot']
            stamps=[expected(frame,scale) for frame in range(window['first'],window['stop'])]
            assert len(stamps)==360 and len(set(stamps))==360
            thumb=Image.new('RGB',(12*108,30*108))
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
                if j%30==15:
                    a=j//30;x,y=360*(a%3),384*(a//3)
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
        assert len(set(t for shot in shots.values() for t in shot['pts']))==2160
        store(output,dict(**identity,shots=shots,selected=False,publicApproval=False))
        print(output,sha(output))


if __name__=='__main__':examine(int(sys.argv[1]))
