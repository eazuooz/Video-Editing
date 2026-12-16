"""Check exact PTS, native RGB and close-up viability of 086 game inserts."""
import hashlib
import io
import sys
import av
from PIL import Image,ImageDraw
from series import P,D,Q,read,sha,reserve,store
from motion086 import cadence, unused, stamp


def clock(file):
    with av.open(str(file)) as source:
        stream,=source.streams
        pts=sorted(p.pts for p in source.demux(stream) if p.pts is not None)
        assert pts==[stamp(j) for j in range(1500)]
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
    survey=P/f'trials/{k}-game-study.json'
    assert n==86 and sha(survey)=='e5c8300586273f6a1eecbaf1ac3777c72e5b97b22e76eb53c9d8c050d10dbd98'
    data=read(survey)
    all_frames=[j for item in data['studyWindows'] for j in range(item['first'],item['stop'])]
    assert len(all_frames)==len(set(all_frames))==984
    base=Q/k
    overview=base/data['overview']
    assert sha(overview)==data['survey']
    pages=read(overview)
    assert all(sha(overview.parent/name)==v['sha256'] for name,v in pages['pages'].items())
    assert sha(P/'motion086.py')==pages['driver']
    assert sha(P/'test_field086.py')==data['mechanism']
    assert sha(P/f'trials/{k}-reference-listening.json')==data['reference']
    assert sha(P/'field086.py')==data['model']
    assert sha(base/data['motionPath'])==data['motion']
    source=data['source']
    folder=D/'game'/source['id']
    file=folder/source['name']
    assert sha(folder/'evidence.json')==data['media'] and sha(file)==source['sha256']==pages['source']
    lead=P/'trials/086-lead-b.json'
    assert sha(lead)==data['candidate']
    meta=read(lead)
    meta['ranges']=pages['ranges']
    unused(meta)
    assert source['sha256']==pages['source'] and meta['id']==source['id']
    assert set(all_frames)<={i for a,b in meta['ranges'] for i in range(a,b)}
    method=sha(P/'select086.py')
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
        assert len(timeline)==1500 and scale==15360
        stream,=movie.streams
        assert stream.time_base.denominator==scale and stream.type=='video'
        stream.thread_count=2
        for window in data['studyWindows']:
            name=window['shot']
            stamps=timeline[window['first']:window['stop']]
            assert len(stamps)==len(set(stamps))=={'G1': 180, 'G2': 180, 'G3': 168, 'G4': 144, 'G5': 156, 'G6': 156}[name]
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
