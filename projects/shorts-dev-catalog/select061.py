"""Keep game timestamps, one unique source time per 60 Hz frame."""
from decisions import *
from PIL import Image
import av
windows=[['G1', 1110, 17049600, 17144832, '위로 올라가 왼쪽으로 꺾고 작은 방까지 이동한다. 복도의 모양을 기억해 둔다.'], ['G2', 575, 8988672, 9065472, '좁은 통로에서 나와 가운데가 빈 큰 방의 위쪽을 따라간다.'], ['G3', 1250, 19239936, 19332096, '왼쪽 끝 공간에서 되돌아와 세로 통로로 내려가고 오른쪽으로 꺾는다.'], ['G4', 1460, 22453248, 22551552, '초록색 방에서 굽은 복도를 지나 세로로 긴 방의 위쪽으로 이동한다.'], ['G5', 1110, 17197056, 17289216, '처음 봤던 작은 방에서 반대로 긴 복도를 돌아와 오른쪽 방을 밝힌다.'], ['G6', 1460, 22579200, 22680576, '아까 본 긴 방에서 아래로 이동하며 남은 바닥과 꺾이는 길이 보인다.']]

def examine():
    base=Q/'061'
    survey=P/'trials/061-maze-survey.json'
    assert sha(survey)=='e91cc3c4268950323fdca99b8b733c86717f49c38c1bc76c48cd5c5f5db31ba3'
    data=read(survey)
    f=P/'trials/061-maze-candidates.json'
    assert sha(f)==data['candidates']
    assert sha(P/'maze061.py')==data['model']
    assert sha(P/'trials/061-reference-listening.json')==data['reference']
    source=data['source']
    folder=D/'game'/source['id']
    file=folder/source['name']
    assert sha(folder/'evidence.json')==data['metadata'] and sha(file)==source['sha256']
    previous=read(f)['exclude']
    assert {str(int(path.stem)):sha(path) for path in (P/'plans').glob('*.json')
            if int(path.stem)<61 and read(path)['clip']==source['id']}=={n:x['plan'] for n,x in previous.items()}
    method=sha(Path(__file__))
    root=base/('corridor-'+method[:16])
    identity=dict(source=source['sha256'],survey=sha(survey),method=method,model=data['model'])
    output=root/'frames.json'
    if output.exists():
        record=read(output)
        assert all(record[k]==v for k,v in identity.items())
        assert all(sha(root/r['review'])==r['sheet'] for r in record['shots'].values())
        print(output,sha(output))
        return
    shots={}
    with reserve('corridor-061'),av.open(str(file)) as movie:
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
            assert len(expected)==(stop-start)*60//15360
            sheet=Image.new('RGB',(1920,90*((len(expected)+11)//12)))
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
                image=full.crop((320,24,1600,744))
                pixels.append(hashlib.sha256(image.tobytes()).hexdigest())
                sheet.paste(image.resize((160,90),Image.Resampling.BILINEAR),(j%12*160,j//12*90))
            assert stamps==expected
            path=root/(name+'.jpg')
            if not path.exists():sheet.save(path,quality=95)
            else:
                import io
                copy=io.BytesIO();sheet.save(copy,format='JPEG',quality=95)
                assert copy.getvalue()==path.read_bytes()
            shots[name]=dict(pts=stamps,pixels=pixels,review=path.name,sheet=sha(path),viewport=[320,24,1280,720],fullFrameHashes=raw,notes=note)
            print(name,len(stamps),len(set(pixels)),stamps[0],stamps[-1])
    assert all(b-a==256 for g in shots.values() for a,b in zip(g['pts'],g['pts'][1:]))
    assert len(set(t for r in shots.values() for t in r['pts']))==sum(len(r['pts'])for r in shots.values())
    store(output,dict(**identity,shots=shots,scale=15360,selected=False,publicApproval=False))
    print(output,sha(output))

if __name__=='__main__':examine()
