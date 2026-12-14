"""Read the House Flipper wall selection, roller and paint change on the original clock."""
from series import D, Q, P, sha, read, reserve, store
from pathlib import Path
from PIL import Image
from fractions import Fraction
import hashlib
import av

# Seconds in the silent licensed game source. End is exclusive.
windows = {
    "G1": (212,217,"창 아래 벽의 칸과 롤러"),
    "G2": (336,341,"문틀 근처와 상단의 긴 칸"),
    "G3": (623,628,"흰 벽과 녹색 벽 사이의 경계"),
    "G4": (1484,1489,"문틀 옆에서 롤러를 들어 올릴 때"),
    "G5": (1606,1611,"창 아래의 새로운 색과 윤곽선"),
}

def inspect():
    report = P/"trials/050-paint-study.json"
    assert sha(report) == "b643317ab2ca61f7295547ef1902b6727820bb81b5c726d23ed11616db60cf95"
    data = read(report)
    source = data["source"]
    base = Q/"050"
    folder = D/"game"/source["id"]
    movie = folder/source["name"]
    assert sha(folder/"evidence.json") == data["metadata"] and sha(movie)==source["sha256"]
    name = sha(Path(__file__))
    root = base/("paint-"+name[:16])
    previous = [p for p in (P/"plans").glob("*.json")
                if int(p.stem)<50 and read(p)["clip"]==source["id"]]
    assert not previous and not data["previous"]
    assert sha(Q/data["leadPath"])==data["lead"]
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
    with reserve("footage-050"), av.open(str(movie)) as f:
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
