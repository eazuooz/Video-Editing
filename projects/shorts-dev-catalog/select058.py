"""Keep game timestamps, including the 16/17ms alternation."""
from decisions import *
from PIL import Image
import av
windows=[['G1', 53, 54400, 61500, '흙길 굽이를 지나 큰 왼쪽과 오른쪽 화살표를 본다.'], ['G2', 74, 80400, 85900, '오른쪽 흰 경계석에 붙었다가 흙길로 들어서서 커다란 왼쪽 화살표 쪽으로 돈다.'], ['G3', 199, 200100, 205800, '왼쪽의 붉은 띠를 바퀴가 지난다. 화면 위쪽에는 03번 기록이 나타난다.'], ['G4', 136, 140000, 146300, '왼쪽 화살표 아래를 지나 한쪽 바퀴가 들렸다가 차체가 기울고 착지한다.'], ['G5', 285, 289000, 294400, '파란 문을 지나 안쪽 가장자리에 바퀴가 올라가고, 차가 한쪽으로 기울었다가 다음 문을 지난다.'], ['G6', 236, 237100, 242400, '왼쪽에 있는 하얀 오른쪽 꺾쇠 표지 옆을 지나 오른쪽으로 길게 돈 다음 내리막과 파란 문을 지난다.']]

def examine():
    base=Q/'058'
    survey=P/'trials/058-drive-survey.json'
    assert sha(survey)=='69e6692182b147cb9f74080989fba08c55acc7ea357abeeda218c6688ed452b6'
    data=read(survey)
    f=P/'trials/058-drive-candidates.json'
    assert sha(f)==data['candidates']
    assert sha(P/'signals058.py')==data['model']
    assert sha(P/'trials/058-reference-listening.json')==data['reference']
    source=data['source']
    folder=D/'game'/source['id']
    file=folder/source['name']
    assert sha(folder/'evidence.json')==data['metadata'] and sha(file)==source['sha256']
    previous=read(f)['exclude']
    assert {str(int(path.stem)):sha(path) for path in (P/'plans').glob('*.json')
            if int(path.stem)<58 and read(path)['clip']==source['id']}=={n:x['plan'] for n,x in previous.items()}
    method=sha(Path(__file__))
    root=base/('arrows-'+method[:16])
    identity=dict(source=source['sha256'],survey=sha(survey),method=method,model=data['model'])
    output=root/'frames.json'
    if output.exists():
        record=read(output)
        assert all(record[k]==v for k,v in identity.items())
        assert all(sha(root/r['review'])==r['sheet'] for r in record['shots'].values())
        print(output,sha(output))
        return
    shots={}
    with reserve('arrows-058'),av.open(str(file)) as movie:
        root.mkdir(exist_ok=True)
        stream=movie.streams.video[0]
        assert not movie.streams.audio and (stream.width,stream.height,str(stream.time_base))==(1920,1080,'1/1000')
        stream.thread_count=2
        for name,window,start,stop,note in windows:
            assert all(start>=round(y*1000) or stop<=round(x*1000) for item in previous.values() for x,y in item['ranges'])
            row,=[r for r in data['observed'] if r['window'][0]==window]
            study=base/row['report']
            assert sha(study)==row['sha256']
            expected=[p for p in read(study)['pts'] if start<=p<stop]
            assert len(expected)==(stop-start)*60//1000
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
    assert all(16<=b-a<=17 for g in shots.values() for a,b in zip(g['pts'],g['pts'][1:]))
    assert len(set(t for r in shots.values() for t in r['pts']))==sum(len(r['pts'])for r in shots.values())
    store(output,dict(**identity,shots=shots,scale=1000,selected=False,publicApproval=False))
    print(output,sha(output))

if __name__=='__main__':examine()
