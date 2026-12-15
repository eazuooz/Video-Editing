"""Keep game timestamps, one unique source time per 60 Hz frame."""
from decisions import *
from PIL import Image
import av
windows=[['G1', 1067520, 1144320, '긴 물결이 왼쪽에서 오른쪽으로 드러나고 이어서 반대편의 길이 나타난다.'], ['G2', 46080, 138240, '짧은 세로 길과 옆으로 놓인 길이 번갈아 나온다.'], ['G3', 268800, 360960, '구부러진 빨간 길과 노란색 방향 전환을 확인한다.'], ['G4', 476160, 568320, '위쪽 가장자리 가까이 난 길과 아래로 향하는 짧은 길을 비교한다.'], ['G5', 744960, 837120, '물결을 지나 옆으로 누운 길과 위로 꺾인 짧은 길이 이어진다.'], ['G6', 1144320, 1221120, '화면 위의 굽은 경로 두 개와 안쪽 세로 길을 차례로 따라간다.']]

def examine():
    base=Q/'063'
    survey=P/'trials/063-sliders.json'
    assert sha(survey)=='954a67bb1bccc8f3bafa594eeae259c12c2663b3ddd88d632ec5159165822e91'
    data=read(survey)
    study=base/data['overview']
    assert data['windows']==windows and sha(study)==data['survey']
    assert all(sha(study.parent/k)==v for k,v in read(study)['pages'].items())
    assert sha(P/'bezier063.py')==data['model'] and sha(P/'trials/063-reference-listening.json')==data['reference']
    source=data['source']
    folder=D/'game'/source['id']
    file=folder/source['name']
    assert sha(folder/'evidence.json')==data['metadata'] and sha(file)==source['sha256']==read(study)['source']
    assert not any(int(p.stem)<63 and read(p)['clip']==source['id'] for p in (P/'plans').glob('*.json'))
    method=sha(Path(__file__))
    root=base/('sliders-'+method[:16])
    identity=dict(source=source['sha256'],survey=sha(survey),method=method,model=data['model'])
    output=root/'frames.json'
    if output.exists():
        record=read(output)
        assert all(record[k]==v for k,v in identity.items())
        assert all(sha(root/r['review'])==r['sheet'] for r in record['shots'].values())
        print(output,sha(output))
        return
    shots={}
    with reserve('sliders-063'),av.open(str(file)) as movie:
        root.mkdir(exist_ok=True)
        stream=movie.streams.video[0]
        assert not movie.streams.audio and (stream.width,stream.height,str(stream.time_base))==(1920,1080,'1/15360')
        stream.thread_count=2
        for name,start,stop,note in windows:
            expected=list(range(start,stop,256))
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
                image=full.crop((240,0,1680,1080))
                pixels.append(hashlib.sha256(image.tobytes()).hexdigest())
                sheet.paste(image.resize((160,120),Image.Resampling.BILINEAR),(j%12*160,j//12*120))
            assert stamps==expected
            path=root/(name+'.jpg')
            if not path.exists():sheet.save(path,quality=95)
            else:
                import io
                copy=io.BytesIO();sheet.save(copy,format='JPEG',quality=95)
                assert copy.getvalue()==path.read_bytes()
            shots[name]=dict(pts=stamps,pixels=pixels,review=path.name,sheet=sha(path),viewport=[240,0,1440,1080],fullFrameHashes=raw,notes=note)
            print(name,len(stamps),len(set(pixels)),stamps[0],stamps[-1])
    assert all(b-a==256 for g in shots.values() for a,b in zip(g['pts'],g['pts'][1:]))
    assert len(set(t for r in shots.values() for t in r['pts']))==sum(len(r['pts'])for r in shots.values())
    store(output,dict(**identity,shots=shots,scale=15360,selected=False,publicApproval=False))
    print(output,sha(output))

if __name__=='__main__':examine()
