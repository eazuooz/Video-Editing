"""Keep game timestamps, one unique source time per 60 Hz frame."""
from decisions import *
from PIL import Image
import av
windows=[['G1', 263, 4153344, 4251648, '상점에서 맨 오른쪽 팩을 열면 다섯 장이 펼쳐진다.'], ['G2', 2, 55296, 159744, '새 판을 고르는 화면에서 덱이 바뀐다. 시작 버튼 왼쪽 아래의 작은 선택란을 확대한다.'], ['G3', 384, 5981184, 6082560, '먼저 산 보라색 팩에서 다섯 장이 펼쳐진다.'], ['G4', 384, 6140928, 6242304, '남은 보라색 팩에서는 세 장이 펼쳐지고 그중 한 장을 쓴다.'], ['G5', 654, 10146816, 10248192, '파란 배경의 팩에서 아래 두 장과 위쪽 손패를 구분한다.'], ['G6', 979, 15384576, 15495168, '승리한 뒤 뜬 결과표에서 시드가 적힌 칸을 확대한다.']]

def examine():
    base=Q/'060'
    survey=P/'trials/060-draw-survey.json'
    assert sha(survey)=='3574b7946adb084b5a37baf45ecf2fce6d79e34844e057963c4271415463c444'
    data=read(survey)
    f=P/'trials/060-draw-candidates.json'
    assert sha(f)==data['candidates']
    assert sha(P/'streams060.py')==data['model']
    assert sha(P/'trials/060-reference-listening.json')==data['reference']
    source=data['source']
    folder=D/'game'/source['id']
    file=folder/source['name']
    assert sha(folder/'evidence.json')==data['metadata'] and sha(file)==source['sha256']
    previous=read(f)['exclude']
    assert {str(int(path.stem)):sha(path) for path in (P/'plans').glob('*.json')
            if int(path.stem)<60 and read(path)['clip']==source['id']}=={n:x['plan'] for n,x in previous.items()}
    method=sha(Path(__file__))
    root=base/('streams-'+method[:16])
    identity=dict(source=source['sha256'],survey=sha(survey),method=method,model=data['model'])
    output=root/'frames.json'
    if output.exists():
        record=read(output)
        assert all(record[k]==v for k,v in identity.items())
        assert all(sha(root/r['review'])==r['sheet'] for r in record['shots'].values())
        print(output,sha(output))
        return
    shots={}
    with reserve('streams-060'),av.open(str(file)) as movie:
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
            stamps=[];pixels=[]
            for frame in movie.decode(stream):
                if frame.pts<start:continue
                if frame.pts>=stop:break
                j=len(stamps)
                assert frame.pts==expected[j]
                stamps.append(frame.pts)
                image=frame.to_image()
                pixels.append(hashlib.sha256(image.tobytes()).hexdigest())
                sheet.paste(image.resize((160,90),Image.Resampling.BILINEAR),(j%12*160,j//12*90))
            assert stamps==expected
            path=root/(name+'.jpg')
            if not path.exists():sheet.save(path,quality=95)
            else:
                import io
                copy=io.BytesIO();sheet.save(copy,format='JPEG',quality=95)
                assert copy.getvalue()==path.read_bytes()
            shots[name]=dict(pts=stamps,pixels=pixels,review=path.name,sheet=sha(path),viewport=[0,0,1920,1080],notes=note)
            print(name,len(stamps),len(set(pixels)),stamps[0],stamps[-1])
    assert all(b-a==256 for g in shots.values() for a,b in zip(g['pts'],g['pts'][1:]))
    assert len(set(t for r in shots.values() for t in r['pts']))==sum(len(r['pts'])for r in shots.values())
    store(output,dict(**identity,shots=shots,scale=15360,selected=False,publicApproval=False))
    print(output,sha(output))

if __name__=='__main__':examine()
