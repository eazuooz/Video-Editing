"""Decode every frame in four independent game windows, preserving the original PTS."""
from decisions import *
from PIL import Image
import av

# G2 breaks at the first crossing of the spikes. G3 picks up in the same room.
windows = [
    ("G1", 247, 256200, 259800, "아래에서 올라와 딸기를 지난 뒤 오른쪽으로 향하는 동선"),
    ("G2", 146, 146000, 149100, "오른쪽 발판에서 가시 위로 진입"),
    ("G3", 146, 149100, 152600, "왼쪽으로 이동 후 아래 안전한 발판에 착지"),
    ("G4", 440, 443000, 446800, "오른쪽으로 오른 뒤 윗길에서 왼쪽 바닥으로 이동")
]

def examine():
    base=Q/'045'
    survey=P/'trials/045-fruit-survey.json'
    draft=P/'drafts/045-study.json'
    assert sha(survey)=='3f35b77805095ed6c1bfa45e06283f6510317ffeb048a1e643b3e903c393c717'
    data=read(survey)
    assert sha(draft)=='2db42b0ebc866e73f43f6a969c410edee0d7b0c7c3162afa58fb7fce9e9a0cab'
    assert [l['shot'] for l in read(draft)['lines'] if l['shot'].startswith('G')]==[v[0] for v in windows]
    f=P/'trials/045-fruit-candidates.json'
    assert sha(f)==data['candidates']
    source=data['source']
    folder=D/'game'/source['id']
    file=folder/source['name']
    assert sha(folder/'evidence.json')==data['metadata'] and sha(file)==source['sha256']
    previous=read(f)['exclude']
    assert {str(int(path.stem)):sha(path) for path in (P/'plans').glob('*.json')
            if int(path.stem)<45 and read(path)['clip']==source['id']}=={n:x['plan'] for n,x in previous.items()}
    method=sha(Path(__file__))
    root=base/('crossing-'+method[:16])
    identity=dict(source=source['sha256'],survey=sha(survey),method=method,draft=sha(draft))
    output=root/'frames.json'
    if output.exists():
        record=read(output)
        assert all(record[k]==v for k,v in identity.items())
        assert all(sha(root/r['review'])==r['sheet'] for r in record['shots'].values())
        print(output,sha(output))
        return
    shots={}
    with reserve('crossing-045'),av.open(str(file)) as movie:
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
    assert shots['G3']['pts'][0]-shots['G2']['pts'][-1] in (16,17)
    assert len(set(t for r in shots.values() for t in r['pts']))==sum(len(r['pts'])for r in shots.values())
    store(output,dict(**identity,shots=shots,scale=1000,selected=False,publicApproval=False))
    print(output,sha(output))

if __name__=='__main__':examine()
