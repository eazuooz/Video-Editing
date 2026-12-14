"""Check only unused Minetest intervals for window occlusion, wall depth and overhangs."""
from series import D, Q, P, sha, read, reserve, store
from pathlib import Path
from PIL import Image
from fractions import Fraction
import hashlib
import av

# Seconds in the silent licensed game source. End is exclusive.
windows = {
    "G1": (676.95, 680.05, "창밖을 보다가 돌 모서리 쪽으로 이동"),
    "G2": (680.05, 683.55, "창밖이 다시 보이고 문을 통과"),
    "G3": (628.75, 633.50, "방 안에서 방향을 바꿀 때 가까운 벽과 먼 벽"),
    "G4": (745, 750.50, "다른 각도에서 돌 사이를 통과할 때"),
    "G5": (152, 155.5, "머리 위로 올려다본 나무"),
}

def inspect():
    report = P/"trials/049-sight-study.json"
    assert sha(report) == "0bfc64cae4f933eaa371306395aa92e7474e2a7a9380aefdd703d78bcf7cbcbb"
    data = read(report)
    source = data["source"]
    base = Q/"049"
    folder = D/"game"/source["id"]
    movie = folder/source["name"]
    assert sha(folder/"evidence.json") == data["metadata"] and sha(movie)==source["sha256"]
    name = sha(Path(__file__))
    root = base/("sight-"+name[:16])
    previous = [p for p in (P/"plans").glob("*.json")
                if int(p.stem)<49 and read(p)["clip"]==source["id"]]
    assert previous==[P/"plans/033.json"] and sha(previous[0])==data["previous"]
    for detail in data["observed"]:
        f = Q/"033"/detail["report"]
        assert sha(f)==detail["sha256"] and sha(f.with_suffix(".jpg"))==detail["sheet"]
    out = root/"frames.json"
    identity = dict(source=source["sha256"], survey=sha(report), method=name, scale=1000)
    if out.exists():
        record=read(out)
        assert all(record[k]==v for k,v in identity.items())
        for shot in record["shots"].values():
            assert sha(root/shot["review"])==shot["sheet"] and sha(root/shot["detail"])==shot["detailSha"]
        print(out,sha(out))
        return
    shots = {}
    with reserve("footage-049"), av.open(str(movie)) as f:
        root.mkdir(exist_ok=True)
        stream=f.streams.video[0]
        stream.thread_count=2
        assert (stream.width, stream.height, stream.time_base)==(1920,1080,Fraction(1,1000))
        assert not f.streams.audio
        for key,(a,z,note) in windows.items():
            assert all(a>=y or z<=x for x,y in data["exclude033"])
            start, stop=round(a*1000),round(z*1000)
            count = round((z-a)*60)
            # A frame can start at 16 or 17 ms on this source clock.
            f.seek(start,stream=stream)
            original=[]
            for packet in f.demux(stream):
                if packet.pts is None:
                    continue
                if packet.pts>stop+300:
                    break
                if start<=packet.pts<stop:
                    original.append(packet.pts)
            original.sort()
            assert len(original)==count and original[0]==start
            assert all(b-a in (16,17) for a,b in zip(original,original[1:]))
            assert all(abs((v-start)*60-j*1000)<=40 for j,v in enumerate(original))
            full = Image.new("RGB",(12*160,90*((count+11)//12)))
            close = Image.new("RGB",(3*400,4*240))
            samples=[round((count-1)*i/11) for i in range(12)]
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
                    target_view=image.crop((460,180,1460,780)).resize((400,240),Image.Resampling.LANCZOS)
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
                            detail=zoom.name,detailSha=sha(zoom),detailOrigin=[460,180],detailPts=[pts[j] for j in samples],
                            notes=note,rangeSeconds=[a,z])
            print(key,len(pts),len(set(hashes)),pts[0],pts[-1])
    assert len(set(t for shot in shots.values() for t in shot["pts"]))==sum(len(s["pts"]) for s in shots.values())
    store(out,dict(**identity,shots=shots,selected=False,publicApproval=False))
    print(out,sha(out))

if __name__=="__main__":
    inspect()
