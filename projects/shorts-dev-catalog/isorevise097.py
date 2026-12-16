"""Check exact PTS, native RGB and close-up viability of 097 game inserts."""
import hashlib
import io
import sys
import av
from PIL import Image,ImageDraw
from series import P,D,Q,read,sha,reserve,store
from fractions import Fraction
from isotiming097 import PTS,stamp


def check_windows(meta, indices):
    assert sha(Q/meta['overview'])==meta['overviewSha']
    assert all(sha(Q/path)==digest for path,digest in meta['pages'].items())
    for key,pin in meta['prior'].items():
        assert sha(P/f'plans/{key}.json')==pin
    requested={stamp(i):stamp(i+1) for i in indices}
    # A picture can straddle two contiguous observation windows, e.g. second 514.
    covered=[]
    for start,end in sorted(meta['observe']):
        if covered and covered[-1][1]>=start:
            covered[-1][1]=max(end,covered[-1][1])
        else:
            covered.append([start,end])
    assert all(any(a*1000<=t and requested[t]<=b*1000 for a,b in covered) for t in requested)
    for path in (P/'plans').glob('*.json'):
        if path.stem=='097':continue
        plan=read(path)
        if plan.get('clip')!=meta['id']:continue
        for shot in plan['gameShots'].values():
            if 'cuts' in shot:
                for cut in shot['cuts']:
                    assert requested.keys().isdisjoint(cut['pts']),path.name
            else:
                assert all(requested[t]<=round(shot['start']*1000) or t>=round(shot['end']*1000) for t in requested),path.name


def emit(sheet,path):
    buf=io.BytesIO()
    sheet.save(buf,format='JPEG',quality=95)
    if not path.exists():
        with path.open('xb') as out:out.write(buf.getvalue())
    assert sha(path)==hashlib.sha256(buf.getvalue()).hexdigest()
    return sha(path)


def examine(n):
    k=f'{n:03}'
    survey=P/f'trials/{k}-game-study-c.json'
    assert n==97 and sha(survey)=='47fdc6edb65eafbfd95d7436774aad726a6651d3e1de009def084e51c643659e'
    data=read(survey)
    all_frames=[j for item in data['studyWindows'] for j in range(item['first'],item['stop'])]
    assert len(all_frames)==len(set(all_frames))==1080
    base=Q/k
    overview=base/data['overview']
    assert sha(overview)==data['survey']
    pages=read(overview)
    assert all(sha(overview.parent/name)==v['sha256'] for name,v in pages['pages'].items())
    assert sha(P/'isomotion097.py')==pages['driver']
    assert sha(P/'test_seating097.py')==data['mechanism']
    assert sha(P/f'trials/{k}-reference-listening.json')==data['reference']
    assert sha(P/'seating097.py')==data['model']
    assert sha(P/data['motionPath'])==data['motion']
    source=data['source']
    folder=D/'game'/source['id']
    file=folder/source['name']
    assert sha(folder/'evidence.json')==data['media'] and sha(file)==source['sha256']==pages['source']
    lead=P/'trials/097-scout-b.json'
    assert sha(lead)==data['candidate']
    meta=read(lead)
    assert pages['draft']==sha(lead) and pages['survey']==meta['pages']
    assert meta['id']==source['id'] and list(v['rangeSeconds']for v in pages['pages'].values())==meta['observe']
    check_windows(meta,all_frames)
    method=sha(P/'isorevise097.py')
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
    prev=base/'contact-0fc6b75fa8b5af07/frames.json'
    assert sha(prev)==data['previous'] and sha(base/'openings-d771aba0d6058a00/samples.json')==data['alternatives']
    before=read(prev)
    assert before['method']==sha(P/'isoselect097.py') and before['source']==source['sha256']
    assert before['survey']==sha(P/'trials/097-game-study-b.json')
    shots={};scale=data['scale']
    with reserve('observations-'+k),av.open(str(file)) as movie:
        root.mkdir(exist_ok=True)
        stream,=movie.streams
        assert stream.type=='video' and stream.time_base==Fraction(1,1000)
        assert (stream.width,stream.height,scale)==(1920,1080,1000)
        clock=dict(scale=scale,step=[16,17],start=stream.start_time,duration=stream.duration,rate=str(stream.average_rate))
        assert clock==data['clock'] and clock['start']==0 and Fraction(clock['rate'])==Fraction(2959650,49321) and stream.base_rate==60
        timeline=PTS
        assert len(timeline)==59193
        stream.thread_count=2
        for window in data['studyWindows']:
            name=window['shot']
            stamps=list(timeline[window['first']:window['stop']])
            assert len(stamps)==len(set(stamps))=={'G1': 180, 'G2': 180, 'G3': 180, 'G4': 180, 'G5': 180, 'G6': 180}[name]
            if name!='G1':
                prior=before['shots'][name]
                assert stamps==prior['pts'] and prior['firstFrame']==window['first']
                for kind,pin in [('review','sheet'),('wide','wideSha'),('detail','detailSha')]:
                    src=prev.parent/prior[kind]
                    dst=root/prior[kind]
                    assert sha(src)==prior[pin]
                    if not dst.exists():
                        with dst.open('xb') as fp:
                            fp.write(src.read_bytes())
                    assert sha(dst)==prior[pin]
                shots[name]=prior
                continue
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
        assert len(set(t for shot in shots.values() for t in shot['pts']))==1080
        store(output,dict(**identity,shots=shots,selected=False,publicApproval=False))
        print(output,sha(output))


if __name__=='__main__':examine(int(sys.argv[1]))
