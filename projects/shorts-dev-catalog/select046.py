"""Decode every frame in four independent game windows, preserving the original PTS."""
from decisions import *
from PIL import Image
import av

# All four windows are half-open. Each PTS step is 256, or 1/60 s.
windows = [
    ("G1",357,5495808,5572608,"왼쪽 노란 마름모와 뒤이어 들린 패"),
    ("G2",34,568320,629760,"기울던 카드가 윗줄로 가며 검은 무늬와 파란 무늬가 분리되는 구간"),
    ("G3",56,866304,946176,"위의 두 그림을 고정해 두고 뒤의 녹색과 보라색 바탕을 대조"),
    ("G4",95,1459200,1526784,"새 패가 펼쳐지면서 보이는 하트와 파란 무늬")
]
focus = {"G1":(493,510),"G2":(593,408),"G3":(510,0),"G4":(635,530)}

def examine():
    base=Q/'046'
    survey=P/'trials/046-card-survey.json'
    draft=P/'drafts/046-study.json'
    assert sha(survey)=='4676ccef09dc7c5d9025337aab699692aae03b57d2b669d118db265cdf034d03'
    data=read(survey)
    assert sha(draft)=='1746267a2a3233edcd53b042e9ba51621743537949482d5da9d356c65ccdd5cd'
    assert [l['shot'] for l in read(draft)['lines'] if l['shot'].startswith('G')]==[v[0] for v in windows]
    f=P/'trials/046-card-candidates.json'
    assert sha(f)==data['candidates']
    source=data['source']
    folder=D/'game'/source['id']
    file=folder/source['name']
    assert sha(folder/'evidence.json')==data['metadata'] and sha(file)==source['sha256']
    previous=read(f)['exclude']
    assert {str(int(path.stem)):sha(path) for path in (P/'plans').glob('*.json')
            if int(path.stem)<46 and read(path)['clip']==source['id']}=={n:x['plan'] for n,x in previous.items()}
    method=sha(Path(__file__))
    root=base/('symbols-'+method[:16])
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
    with reserve('symbols-046'),av.open(str(file)) as movie:
        root.mkdir(exist_ok=True)
        stream=movie.streams.video[0]
        assert not movie.streams.audio and (stream.width,stream.height,str(stream.time_base))==(1920,1080,'1/15360')
        stream.thread_count=2
        for name,window,start,stop,note in windows:
            assert all(start>=round(y*15360) or stop<=round(x*15360) for item in previous.values() for x,y in item['ranges'])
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
