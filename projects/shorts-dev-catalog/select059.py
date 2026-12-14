"""Keep game timestamps, one unique source time per 60 Hz frame."""
from decisions import *
from PIL import Image
import av
windows=[['G1', 178, 2749440, 2850816, '회색 광물과 검은 지대 사이에서 물가 쪽에 서 있는 인물을 가리킨다.'], ['G2', 535, 8306688, 8404992, '화면에 나란히 열린 칸과 그 위로 표시되는 설명 상자를 살핀다.'], ['G3', 36, 715776, 814080, '창이 닫힌 뒤 걷기 시작하며 아래에 물가가 나타나고 오른쪽으로 나무가 밀려난다.'], ['G4', 234, 3667968, 3753984, '창 가운데에 보이는 재료와 오른쪽의 초록색 진행 막대를 대조한다.'], ['G5', 441, 6862848, 6955008, '위쪽 물건과 빈칸을 살핀 뒤 창을 닫는다. 바닥에는 초록색 표시가 보인다.'], ['G6', 207, 3280896, 3388416, '인물의 오른쪽에 검은 광물, 왼쪽에 회색 지대, 아래에 물가가 함께 보인다.']]

def examine():
    base=Q/'059'
    survey=P/'trials/059-ore-survey.json'
    assert sha(survey)=='ae1a64cefa5e589f6547562893e3469208f41318625e6f9ab26ed0a42973d037'
    data=read(survey)
    f=P/'trials/059-ore-candidates.json'
    assert sha(f)==data['candidates']
    assert sha(P/'islands059.py')==data['model']
    assert sha(P/'trials/059-reference-listening.json')==data['reference']
    source=data['source']
    folder=D/'game'/source['id']
    file=folder/source['name']
    assert sha(folder/'evidence.json')==data['metadata'] and sha(file)==source['sha256']
    previous=read(f)['exclude']
    assert {str(int(path.stem)):sha(path) for path in (P/'plans').glob('*.json')
            if int(path.stem)<59 and read(path)['clip']==source['id']}=={n:x['plan'] for n,x in previous.items()}
    method=sha(Path(__file__))
    root=base/('islands-'+method[:16])
    identity=dict(source=source['sha256'],survey=sha(survey),method=method,model=data['model'])
    output=root/'frames.json'
    if output.exists():
        record=read(output)
        assert all(record[k]==v for k,v in identity.items())
        assert all(sha(root/r['review'])==r['sheet'] for r in record['shots'].values())
        print(output,sha(output))
        return
    shots={}
    with reserve('islands-059'),av.open(str(file)) as movie:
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
