"""Keep game timestamps, one unique source time per 60 Hz frame."""
from decisions import *
from PIL import Image
import av
windows=[['G1', 104, 1634304, 1726464, '출발선이 기체 아래로 다가오고 초록색의 가장자리 표시가 커진다.'], ['G2', 142, 2184192, 2270208, '체크무늬 가로줄을 지나고 남은 바퀴 수가 보인다.'], ['G3', 496, 7713792, 7815168, '주황색 하늘 아래에서 양쪽 가장자리가 휘며 방향이 달라진다.'], ['G4', 1182, 18195456, 18284544, '밝은 도로의 빨간 가장자리 표시를 비교한다.'], ['G5', 555, 8693760, 8779776, '노란 가장자리와 먼 건물의 상대적인 움직임이 보인다.'], ['G6', 666, 10232832, 10331136, '점프하면 비어 있는 구간 아래로 도시가 보이고 노면으로 돌아온다.']]

def examine():
    base=Q/'062'
    survey=P/'trials/062-race-survey.json'
    assert sha(survey)=='80b151362c8c7ad3069c353a77e1b61c713dffe818a01e762a6538e867961419'
    data=read(survey)
    f=P/'trials/062-race-candidates.json'
    assert sha(f)==data['candidates']
    assert sha(P/'delivery_map062.py')==data['model']
    assert sha(P/'trials/062-reference-listening.json')==data['reference']
    source=data['source']
    folder=D/'game'/source['id']
    file=folder/source['name']
    assert sha(folder/'evidence.json')==data['metadata'] and sha(file)==source['sha256']
    previous=read(f)['exclude']
    assert {str(int(path.stem)):sha(path) for path in (P/'plans').glob('*.json')
            if int(path.stem)<62 and read(path)['clip']==source['id']}=={n:x['plan'] for n,x in previous.items()}
    method=sha(Path(__file__))
    root=base/('course-'+method[:16])
    identity=dict(source=source['sha256'],survey=sha(survey),method=method,model=data['model'])
    output=root/'frames.json'
    if output.exists():
        record=read(output)
        assert all(record[k]==v for k,v in identity.items())
        assert all(sha(root/r['review'])==r['sheet'] for r in record['shots'].values())
        print(output,sha(output))
        return
    shots={}
    with reserve('course-062'),av.open(str(file)) as movie:
        root.mkdir(exist_ok=True)
        stream=movie.streams.video[0]
        assert not movie.streams.audio and (stream.width,stream.height,str(stream.time_base))==(1920,1080,'1/15360')
        stream.thread_count=2
        for name,window,start,stop,note in windows:
            assert all(start>=round(y*15360) or stop<=round(x*15360) for item in previous.values() for x,y in item['ranges'])
            row,=[r for r in data['observed'] if r['window'][0]==window]
            study=base/row['report']
            assert sha(study)==row['sha256'] and read(study)['source']==data['candidates']
            expected=[p for p in read(study)['pts'] if start<=p<stop]
            assert len(expected)==(stop-start)*60//15360
            sheet=Image.new('RGB',(1920,120*((len(expected)+11)//12)))
            movie.seek(start,stream=stream)
            stamps=[];pixels=[];raw=[]
            for frame in movie.decode(stream):
                if frame.pts<start:continue
                if frame.pts>=stop:break
                j=len(stamps)
                assert frame.pts==expected[j]
                stamps.append(frame.pts)
                full=frame.to_image()
                raw.append(hashlib.sha256(full.tobytes()).hexdigest())
                image=full.crop((320,26,1600,986))
                pixels.append(hashlib.sha256(image.tobytes()).hexdigest())
                sheet.paste(image.resize((160,120),Image.Resampling.BILINEAR),(j%12*160,j//12*120))
            assert stamps==expected
            path=root/(name+'.jpg')
            if not path.exists():sheet.save(path,quality=95)
            else:
                import io
                copy=io.BytesIO();sheet.save(copy,format='JPEG',quality=95)
                assert copy.getvalue()==path.read_bytes()
            shots[name]=dict(pts=stamps,pixels=pixels,review=path.name,sheet=sha(path),viewport=[320,26,1280,960],fullFrameHashes=raw,notes=note)
            print(name,len(stamps),len(set(pixels)),stamps[0],stamps[-1])
    assert all(b-a==256 for g in shots.values() for a,b in zip(g['pts'],g['pts'][1:]))
    assert len(set(t for r in shots.values() for t in r['pts']))==sum(len(r['pts'])for r in shots.values())
    store(output,dict(**identity,shots=shots,scale=15360,selected=False,publicApproval=False))
    print(output,sha(output))

if __name__=='__main__':examine()
