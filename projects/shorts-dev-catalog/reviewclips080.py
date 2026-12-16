"""Check exact PTS, native RGB and close-up viability of 080 game inserts."""
import hashlib
import io
import sys
import av
from PIL import Image,ImageDraw
from series import P,D,Q,read,sha,reserve,store
from overview080 import cadence


def clock(file):
    with av.open(str(file)) as source:
        stream,=source.streams
        pts=sorted(p.pts for p in source.demux(stream) if p.pts is not None)
        from frames080 import expand,validate
        validate(pts,expand(pts))
        return pts


def emit(sheet,path):
    buf=io.BytesIO()
    sheet.save(buf,format='JPEG',quality=95)
    if not path.exists():
        with path.open('xb') as out:out.write(buf.getvalue())
    assert sha(path)==hashlib.sha256(buf.getvalue()).hexdigest()
    return sha(path)


def examine(n):
    k=f'{n:03}'
    survey=P/f'trials/{k}-game-study-v2.json'
    assert n==80 and sha(survey)=='2c47bccd775c9a84e6b33bfe04db28ff2d581e7fe8d057837d78c30cc7596fdd'
    data=read(survey)
    all_frames=[j for item in data['studyWindows'] for j in range(item['first'],item['stop'])]
    assert len(all_frames)==len(set(all_frames))==2160
    base=Q/k
    overview=base/data['overview']
    assert sha(overview)==data['survey']
    pages=read(overview)
    assert all(sha(overview.parent/name)==v for name,v in pages['pages'].items())
    assert sha(P/'overview080.py')==pages['method']
    assert sha(P/'test_frames080.py')==data['mechanism']
    assert sha(P/f'trials/{k}-reference-listening.json')==data['reference']
    assert sha(P/'frames080.py')==data['model']
    assert sha(base/data['motionPath'])==data['motion']
    source=data['source']
    folder=D/'game'/source['id']
    file=folder/source['name']
    assert sha(folder/'evidence.json')==data['media'] and sha(file)==source['sha256']==pages['source']
    assert not any(int(p.stem)<n and read(p).get('clip')==source['id'] for p in (P/'plans').glob('*.json') if p.stem.isdigit())
    method=sha(P/'reviewclips080.py')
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
    shots={};scale=data['scale']
    with reserve('observations-'+k),av.open(str(file)) as movie:
        root.mkdir(exist_ok=True)
        assert cadence(file)==pages['clock']
        timeline=clock(file)
        assert len(timeline)==6638 and scale==1000
        stream,=movie.streams
        assert stream.time_base.denominator==scale and stream.type=='video'
        stream.thread_count=2
        for window in data['studyWindows']:
            name=window['shot']
            stamps=timeline[window['first']:window['stop']]
            assert len(stamps)==360 and len(set(stamps))==360
            thumb=Image.new('RGB',(18*108,20*108))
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
                thumb.paste(view.resize((108,108),Image.Resampling.BILINEAR),(108*(j%18),108*(j//18)))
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
        for name,digest in data['previous']['sheets'].items():
            if not name.startswith('G6'):
                assert sha(root/name)==digest
        store(output,dict(**identity,shots=shots,selected=False,publicApproval=False))
        print(output,sha(output))


if __name__=='__main__':examine(int(sys.argv[1]))
