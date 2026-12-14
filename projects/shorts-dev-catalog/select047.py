"""Inspect individual 60 fps frames in non-overlapping walking shots for 047."""
from decisions import *
from PIL import Image
import av

# Name, survey window, start and exclusive end in ticks, observation to verify.
windows = [
    ("G1",56,round(61.5*15360),round(66.5*15360),"물음표가 뜨는 인물이 바위를 돌아 아래쪽으로 내려오는가"),
    ("G2",384,399*15360,403*15360,"고정된 화면에서 흙길 굽이를 따라 오른쪽으로 걸어가는가"),
    ("G3",130,132*15360,137*15360,"수레를 지나는 사람이 몇 명이며 같은 길을 사용하는가"),
]
focus = {"G1":(833,345),"G2":(842,342),"G3":(458,172)}


def examine():
    base=Q/'047'
    survey=P/'trials/047-route-survey.json'
    draft=P/'drafts/047-study.json'
    assert sha(survey)=='1fde243f6d0f2a949fe2e596b372e635302678c3077dcb3e8c2412c2e9c1a545'
    data=read(survey)
    assert sha(draft)==data['draft']
    assert [l['shot'] for l in read(draft)['lines'] if l['shot'].startswith('G')]==[v[0] for v in windows]
    f=P/'trials/047-route-candidates.json'
    assert sha(f)==data['candidates']
    source=data['source']
    folder=D/'game'/source['id']
    file=folder/source['name']
    assert sha(folder/'evidence.json')==data['metadata'] and sha(file)==source['sha256']
    previous=read(f)['exclude031']
    prior=[path for path in (P/'plans').glob('*.json')
           if int(path.stem)<47 and read(path)['clip']==source['id']]
    assert prior==[P/'plans/031.json']
    assert [[g['start'],g['end']] for g in read(prior[0])['gameShots'].values()]==previous
    method=sha(Path(__file__))
    root=base/('walk-'+method[:16])
    identity=dict(source=source['sha256'],survey=sha(survey),method=method,draft=sha(draft))
    output=root/'frames.json'
    if output.exists():
        record=read(output)
        assert all(record[k]==v for k,v in identity.items())
        assert all(sha(root/r['review'])==r['sheet'] for r in record['shots'].values())
        assert all(sha(root/r['detail'])==r['detailSha'] for r in record['shots'].values())
        print(output,sha(output))
        return
    shots={}
    with reserve('walk-047'),av.open(str(file)) as movie:
        root.mkdir(exist_ok=True)
        stream=movie.streams.video[0]
        assert not movie.streams.audio and (stream.width,stream.height,str(stream.time_base))==(1920,1080,'1/15360')
        stream.thread_count=2
        for name,window,start,stop,note in windows:
            assert all(start>=round(y*15360) or stop<=round(x*15360) for x,y in previous)
            row,=[r for r in data['observed'] if r['window'][0]==window]
            study=base/row['report']
            assert sha(study)==row['sha256']
            expected=[p for p in read(study)['pts'] if start<=p<stop]
            assert len(expected)==(stop-start)//256
            sheet=Image.new('RGB',(1920,90*((len(expected)+11)//12)))
            assert expected==list(range(start,stop,256))
            x,y=focus[name]
            enlarged=Image.new('RGB',(2*650,2*458))
            choices=[len(expected)*j//8 for j in [1,3,5,7]]
            movie.seek(start,stream=stream)
            stamps=[];pixels=[]
            for frame in movie.decode(stream):
                if frame.pts<start:continue
                if frame.pts>=stop:break
                j=len(stamps)
                assert frame.pts==expected[j]
                stamps.append(frame.pts)
                image=frame.to_image()
                if j in choices:
                    k=choices.index(j)
                    enlarged.paste(image.crop((x,y,x+650,y+458)),(k%2*650,k//2*458))
                pixels.append(hashlib.sha256(image.tobytes()).hexdigest())
                sheet.paste(image.resize((160,90),Image.Resampling.BILINEAR),(j%12*160,j//12*90))
            assert stamps==expected
            path=root/(name+'.jpg')
            if not path.exists():sheet.save(path,quality=95)
            else:
                import io
                copy=io.BytesIO();sheet.save(copy,format='JPEG',quality=95)
                assert copy.getvalue()==path.read_bytes()
            detail=root/(name+'-detail.png')
            if detail.exists():
                with Image.open(detail) as saved:assert saved.tobytes()==enlarged.tobytes()
            else:
                with detail.open('xb') as f:enlarged.save(f,format='PNG')
            shots[name]=dict(detail=detail.name,detailSha=sha(detail),detailOrigin=[x,y],detailPts=[stamps[k]for k in choices],pts=stamps,pixels=pixels,review=path.name,sheet=sha(path),viewport=[0,0,1920,1080],notes=note)
            print(name,len(stamps),len(set(pixels)),stamps[0],stamps[-1])
    assert all(b-a==256 for r in shots.values() for a,b in zip(r['pts'],r['pts'][1:]))
    assert len(set(t for r in shots.values() for t in r['pts']))==sum(len(r['pts'])for r in shots.values())
    store(output,dict(**identity,shots=shots,scale=15360,selected=False,publicApproval=False))
    print(output,sha(output))

if __name__=='__main__':examine()
