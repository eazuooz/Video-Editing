"""Keep game timestamps, including the 16/17ms alternation."""
from decisions import *
from PIL import Image
import av
windows=[['G1', 45, 45000, 49400, '좁은 길에서 왼쪽 턱을 지나 오른쪽으로 올라가 다시 내려가는 움직임'], ['G2', 45, 49800, 54800, '왼쪽에서 뛰어 첫 발판으로 이동하고 발판과 함께 올라간 뒤 왼쪽 위에 도착'], ['G3', 174, 179200, 184000, '오른쪽에서 낮은 쪽으로 낙하한 뒤 다음 턱에 올라선다'], ['G4', 214, 214000, 217000, '계단에서 왼쪽으로 움직여 작은 기둥에 착지한 뒤 구체에 접근'], ['G5', 365, 371000, 377000, '문 앞을 지나 위쪽 선반에 오른 다음 아래 바닥으로 다시 떨어진다'], ['G6', 464, 469600, 475800, '오른쪽에서 출발해 움직이는 발판을 타고 오르고 위쪽 출구로 이동']]

def examine():
    base=Q/'056'
    survey=P/'trials/056-jump-survey.json'
    assert sha(survey)=='8892fd11e3f9e357ed5d3e120261f62baaf4cb6f07879e0c7cd3bac025c0be6d'
    data=read(survey)
    f=P/'trials/056-jump-candidates.json'
    assert sha(f)==data['candidates']
    assert sha(P/'airtime056.py')==data['model']
    assert sha(P/'trials/056-reference-listening.json')==data['reference']
    source=data['source']
    folder=D/'game'/source['id']
    file=folder/source['name']
    assert sha(folder/'evidence.json')==data['metadata'] and sha(file)==source['sha256']
    previous=read(f)['exclude']
    assert {str(int(path.stem)):sha(path) for path in (P/'plans').glob('*.json')
            if int(path.stem)<56 and read(path)['clip']==source['id']}=={n:x['plan'] for n,x in previous.items()}
    method=sha(Path(__file__))
    root=base/('leaps-'+method[:16])
    identity=dict(source=source['sha256'],survey=sha(survey),method=method,model=data['model'])
    output=root/'frames.json'
    if output.exists():
        record=read(output)
        assert all(record[k]==v for k,v in identity.items())
        assert all(sha(root/r['review'])==r['sheet'] for r in record['shots'].values())
        print(output,sha(output))
        return
    shots={}
    with reserve('leaps-056'),av.open(str(file)) as movie:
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
