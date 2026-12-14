"""Read the Balatro deck count, replenishment and changes to the hand on the original clock."""
from series import D, Q, P, sha, read, reserve, store
from pathlib import Path
from PIL import Image
from fractions import Fraction
import hashlib
import av

# Seconds in the silent licensed game source. End is exclusive.
windows = {'G1': (5, 13, '시작 메뉴의 Abandoned Deck 문구와 시작 버튼이 보인다. 검은 전환을 지나 오른쪽에 카드 더미가 나온다.'), 'G2': (65, 73, '회색 바탕에서 손패 일부가 위로 이동하고 빈자리에 카드가 채워진다. 붉은 가위표 두 개와 같은 숫자가 반복된다.'), 'G3': (104, 112, '초록색 바탕에 손패 선택과 해제, 세 장이 가운데 놓이고 다시 펼쳐지는 순간이 있다.'), 'G4': (112, 120, '초록색 바탕에 손패 선택과 해제, 세 장이 가운데 놓이고 다시 펼쳐지는 순간이 있다.'), 'G5': (155, 163, '붉은 바탕에서 손패가 여러 차례 갱신된다. 별도의 판 효과가 있으므로 보충 수의 일반화는 피한다.'), 'G6': (232, 240, '팩 선택 뒤 다음 판 시작과 여덟 장이 보이는 구간, 이어지는 한 장 버리기를 구별한다.'), 'G7': (392, 400, '팩이 펼쳐지고 한 장을 선택하는 상점 장면. 일반 손패와 구분한다.'), 'G8': (535, 543, '오른쪽 카드 더미에서 패가 펼쳐진다. 추가 조건이 화면 가운데에 나온다.'), 'G9': (810, 818, '연속한 패가 나오고 마지막에 강화용 카드가 나타난다. 시작 시 덱과 동일하다고 가정하지 않는다.')}

def inspect():
    report = P/"trials/053-card-survey.json"
    assert sha(report) == "2d8d09a9c62085b3e04f570ed1acf0e0b66542f415d1dc76bdf60f479fe160f9"
    data = read(report)
    source = data["source"]
    base = Q/"053"
    folder = D/"game"/source["id"]
    movie = folder/source["name"]
    assert sha(folder/"evidence.json") == data["metadata"] and sha(movie)==source["sha256"]
    name = sha(Path(__file__))
    root = base/("cards-detail-"+name[:16])
    assert {k:list(v) for k,v in windows.items()}==data['windows']
    previous = [p for p in (P/"plans").glob("*.json")
                if p.stem.isdigit() and int(p.stem)<53 and read(p)["clip"]==source["id"]]
    assert {str(int(p.stem)) for p in previous}==set(data['previous'])=={'26','46'}
    for prior in previous:
        old=data['previous'][str(int(prior.stem))]
        assert sha(prior)==old['plan']
        assert all(l>=b or r<=a for l,r,_ in windows.values() for a,b in old['ranges'])
    assert sha(P/'trials/053-card-candidates.json')==data['candidates']
    for detail in data["observed"]:
        f = base/detail["report"]
        assert sha(f)==detail["sha256"] and sha(f.with_suffix(".jpg"))==detail["sheet"]
    out = root/"frames.json"
    identity = dict(source=source["sha256"], survey=sha(report), method=name, scale=15360)
    if out.exists():
        record=read(out)
        assert all(record[k]==v for k,v in identity.items())
        for shot in record["shots"].values():
            assert sha(root/shot["review"])==shot["sheet"] and sha(root/shot["detail"])==shot["detailSha"]
        print(out,sha(out))
        return
    shots = {}
    with reserve("footage-053"), av.open(str(movie)) as f:
        root.mkdir(exist_ok=True)
        stream=f.streams.video[0]
        stream.thread_count=2
        assert (stream.width, stream.height, stream.time_base)==(1920,1080,Fraction(1,15360))
        assert not f.streams.audio
        for key,(a,z,note) in windows.items():
            start, stop=a*15360,z*15360
            original=range(start,stop,256)
            count=len(original)
            assert count==(z-a)*60
            full = Image.new("RGB",(12*160,90*((count+11)//12)))
            close = Image.new("RGB",(3*400,4*240))
            samples=[round((count-1)*i/11) for i in range(12)]
            origin=(450,160) if key=='G1' else (490,380) if key=='G7' else (495,480)
            x,y=origin
            pts, hashes = [], []
            f.seek(start,stream=stream)
            for frame in f.decode(stream):
                if frame.pts<start:
                    continue
                if frame.pts>=stop:
                    break
                k=len(pts)
                assert not frame.is_corrupt and k<count
                assert frame.pts==original[k]
                image=frame.to_image()
                pts.append(frame.pts)
                hashes.append(hashlib.sha256(image.tobytes()).hexdigest())
                full.paste(image.resize((160,90),Image.Resampling.BILINEAR),(k%12*160,k//12*90))
                if k in samples:
                    j=samples.index(k)
                    target_view=image.crop((x,y,x+1000,y+600)).resize((400,240),Image.Resampling.LANCZOS)
                    if key not in ('G1','G7'):
                        target_view.paste(image.crop((1620,810,1920,1080)).resize((120,108),Image.Resampling.LANCZOS),(280,132))
                    close.paste(target_view,(j%3*400,j//3*240))
            assert len(pts)==count
            frames=root/(key+".jpg")
            zoom=root/(key+"-centre.png")
            for target,image,fmt in [(frames,full,"JPEG"),(zoom,close,"PNG")]:
                import io
                payload=io.BytesIO()
                image.save(payload,format=fmt,quality=95)
                if not target.exists():
                    with target.open('xb') as out_file:out_file.write(payload.getvalue())
                assert target.read_bytes()==payload.getvalue()
            shots[key]=dict(pts=pts, pixels=hashes, viewport=[0,0,1920,1080], review=frames.name, sheet=sha(frames),
                            detail=zoom.name,detailSha=sha(zoom),detailOrigin=list(origin),detailDeck=None if key in ("G1","G7") else [1620,810,300,270],detailPts=[pts[j] for j in samples],
                            notes=note,rangeSeconds=[a,z])
            print(key,len(pts),len(set(hashes)),pts[0],pts[-1])
    assert len(set(t for shot in shots.values() for t in shot["pts"]))==sum(len(s["pts"]) for s in shots.values())
    store(out,dict(**identity,shots=shots,selected=False,publicApproval=False))
    print(out,sha(out))

if __name__=="__main__":
    inspect()
