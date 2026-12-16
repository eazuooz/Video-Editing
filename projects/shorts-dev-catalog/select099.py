"""Check exact PTS, native RGB and close-up viability of 099 game inserts."""
import hashlib
import io
import sys
import av
from PIL import Image,ImageDraw
from series import P,D,Q,read,sha,reserve,store
from fractions import Fraction
from timing099 import TOTAL, SCALE, STEP, stamp, expand


def check_windows(meta, indices):
    assert sha(Q/meta['overview'])==meta['overviewSha']
    assert all(sha(Q/path)==digest for path,digest in meta['pages'].items())
    for key,pin in meta['prior'].items():
        assert sha(P/f'plans/{key}.json')==pin
    requested={stamp(i) for i in indices}
    # A frame may span two adjacent observation intervals.
    covered=[]
    for start,end in sorted(meta['observe']):
        if covered and covered[-1][1]>=start:
            covered[-1][1]=max(end,covered[-1][1])
        else:
            covered.append([start,end])
    assert all(any(a*SCALE<=t and t+STEP<=b*SCALE for a,b in covered) for t in requested)
    for path in (P/'plans').glob('*.json'):
        if path.stem=='099':continue
        plan=read(path)
        if plan.get('clip')!=meta['id']:continue
        for shot in plan['gameShots'].values():
            if 'cuts' in shot:
                for cut in shot['cuts']:
                    assert requested.isdisjoint(cut['pts']),path.name
            else:
                assert all(t+STEP<=round(shot['start']*SCALE) or t>=round(shot['end']*SCALE) for t in requested),path.name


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
    assert n==99 and sha(survey)=='ce5a1c05e3eab9c76105df602df8e0eb3a42cef6a923901098ba73b387694dca'
    data=read(survey)
    all_frames=[j for item in data['studyWindows'] for j in range(item['first'],item['stop'])]
    assert len(all_frames)==len(set(all_frames))==540
    base=Q/k
    overview=base/data['overview']
    assert sha(overview)==data['survey']
    pages=read(overview)
    assert all(sha(overview.parent/name)==v['sha256'] for name,v in pages['pages'].items())
    assert sha(P/'motion099.py')==pages['driver']
    assert sha(P/'test_rewards099.py')==data['mechanism']
    assert sha(P/f'trials/{k}-reference-listening.json')==data['reference']
    assert sha(P/'rewards099.py')==data['model']
    assert sha(P/data['motionPath'])==data['motion']
    source=data['source']
    folder=D/'game'/source['id']
    file=folder/source['name']
    assert sha(folder/'evidence.json')==data['media'] and sha(file)==source['sha256']==pages['source']
    lead=P/'trials/099-scout.json'
    assert sha(lead)==data['candidate']
    meta=read(lead)
    assert pages['draft']==sha(lead) and pages['survey']==meta['pages']
    assert meta['id']==source['id'] and list(v['rangeSeconds']for v in pages['pages'].values())==meta['observe']
    check_windows(meta,all_frames)
    assert sha(P/'timing099.py')==data['timing']
    method=sha(P/'select099.py')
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
        stream,=movie.streams
        assert stream.type=='video' and stream.time_base==Fraction(1,SCALE)
        assert (stream.width,stream.height,scale)==(1920,1080,SCALE)
        clock=dict(scale=scale,step=STEP,start=stream.start_time,duration=stream.duration,rate=str(stream.average_rate))
        assert clock==data['clock'] and clock['start']==0 and Fraction(clock['rate'])==Fraction(30000,1001) and stream.base_rate==stream.average_rate
        timeline=range(0,stream.duration,STEP)
        assert len(timeline)==TOTAL
        stream.thread_count=2
        for window in data['studyWindows']:
            name=window['shot']
            stamps=list(timeline[window['first']:window['stop']])
            assert len(stamps)==len(set(stamps))==108
            assert len(expand(stamps))==216 and stamps==[stamp(i) for i in range(window['first'],window['stop'])]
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
        assert len(set(t for shot in shots.values() for t in shot['pts']))==540
        store(output,dict(**identity,shots=shots,selected=False,publicApproval=False))
        print(output,sha(output))


if __name__=='__main__':examine(int(sys.argv[1]))
