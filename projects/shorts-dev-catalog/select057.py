"""Keep game timestamps, including the 1001 ticks of each source frame."""
from decisions import *
from PIL import Image
import av
windows=[['G1', 470, 28386358, 28839811, '흙에서 키 작은 풀밭으로 건너가 나무 벽 옆을 지나 그루터기가 있는 바깥 경사에 이른다.'], ['G2', 222, 13323310, 13635622, '두 돌 사이를 지나 풀과 흙의 경계를 넘는다. 색이 바뀌는 선에서 절벽처럼 떨어지지 않는다.'], ['G3', 821, 49350301, 49677628, '포장된 길에서 시점을 돌리면 돌길 아래로 흙길이 울타리 쪽으로 내려간다. 지면을 위에서 보는 구도로 전환한다.'], ['G4', 431, 26412386, 26748722, '집 바깥으로 돌면서 지붕 그림자를 벗어난다. 밝은 풀과 어두운 흙의 경계를 지난다.'], ['G5', 70, 4773769, 5091086, '사다리를 오르면서 시선이 내려가 울타리 밖 비탈과 오른쪽 물가가 같이 보인다.'], ['G6', 898, 54134080, 54437383, '옆에서 본 집 옆 비탈. 같은 풀밭을 돌아서며 오른쪽과 왼쪽으로 달린다.']]

def examine():
    base=Q/'057'
    survey=P/'trials/057-slope-survey.json'
    assert sha(survey)=='d03494407f5c1118c57f739873865604a951932bc7bd9c009e72d152dee9bbd8'
    data=read(survey)
    f=P/'trials/057-slope-candidates.json'
    assert sha(f)==data['candidates']
    assert sha(P/'slope057.py')==data['model']
    assert sha(P/'trials/057-reference-listening.json')==data['reference']
    source=data['source']
    folder=D/'game'/source['id']
    file=folder/source['name']
    assert sha(folder/'evidence.json')==data['metadata'] and sha(file)==source['sha256']
    previous=read(f)['exclude']
    assert {str(int(path.stem)):sha(path) for path in (P/'plans').glob('*.json')
            if int(path.stem)<57 and read(path)['clip']==source['id']}=={n:x['plan'] for n,x in previous.items()}
    method=sha(Path(__file__))
    root=base/('coast-'+method[:16])
    identity=dict(source=source['sha256'],survey=sha(survey),method=method,model=data['model'])
    output=root/'frames.json'
    if output.exists():
        record=read(output)
        assert all(record[k]==v for k,v in identity.items())
        assert all(sha(root/r['review'])==r['sheet'] for r in record['shots'].values())
        print(output,sha(output))
        return
    shots={}
    with reserve('coast-057'),av.open(str(file)) as movie:
        root.mkdir(exist_ok=True)
        stream=movie.streams.video[0]
        assert not movie.streams.audio and (stream.width,stream.height,str(stream.time_base))==(1920,1080,'1/60000')
        stream.thread_count=2
        for name,window,start,stop,note in windows:
            assert all(start>=round(y*60000) or stop<=round(x*60000) for item in previous.values() for x,y in item['ranges'])
            row,=[r for r in data['observed'] if r['window'][0]==window]
            study=base/row['report']
            assert sha(study)==row['sha256']
            expected=[p for p in read(study)['pts'] if start<=p<stop]
            assert len(expected)==(stop-start)//1001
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
    assert all(b-a==1001 for g in shots.values() for a,b in zip(g['pts'],g['pts'][1:]))
    assert len(set(t for r in shots.values() for t in r['pts']))==sum(len(r['pts'])for r in shots.values())
    store(output,dict(**identity,shots=shots,scale=60000,selected=False,publicApproval=False))
    print(output,sha(output))

if __name__=='__main__':examine()
