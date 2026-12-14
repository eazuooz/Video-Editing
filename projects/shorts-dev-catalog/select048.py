"""Record actual presentation timestamps and close views of the boots in PRAGMATA."""
from series import D, Q, P, sha, read, reserve, store
from pathlib import Path
from PIL import Image
from fractions import Fraction
import hashlib
import av

# Seconds in the silent licensed game source. End is exclusive.
windows = {
    "G1": (195.5, 199.8, "평지에서 첫 계단으로"),
    "G2": (199.8, 202.6, "문 앞에서 잠깐 멈춘 두 발"),
    "G3": (202.6, 206.5, "방향을 바꾸고 내려온 뒤 다시 오르기"),
    "G4": (213.25, 217.55, "아래쪽 평지와 계단 사이를 다시 지나기"),
}

def inspect():
    report = P/"trials/048-contact-study.json"
    assert sha(report) == "b83f9aceb0beff6c84019fafb3b8158d311eff6a9649d0fceb52fcd0a941c72d"
    data = read(report)
    source = data["source"]
    base = Q/"048"
    folder = D/"game"/source["id"]
    movie = folder/source["name"]
    assert sha(folder/"evidence.json") == data["metadata"] and sha(movie)==source["sha256"]
    name = sha(Path(__file__))
    root = base/("steps-"+name[:16])
    previous = [p for p in (P/"plans").glob("*.json")
                if int(p.stem)<48 and read(p)["clip"]==source["id"]]
    assert previous==[P/"plans/029.json"] and sha(previous[0])==data["previous"]
    for detail in data["observed"]:
        f = base/detail["report"]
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
    with reserve("footage-048"), av.open(str(movie)) as f:
        root.mkdir(exist_ok=True)
        stream=f.streams.video[0]
        stream.thread_count=2
        assert (stream.width, stream.height, stream.time_base)==(1920,1080,Fraction(1,1000))
        assert not f.streams.audio
        for key,(a,z,note) in windows.items():
            assert all(a>=y or z<=x for x,y in data["exclude029"])
            start, stop=round(a*1000),round(z*1000)
            count = round((z-a)*60)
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
                assert abs(frame.pts-start-k*1000/60) < .51
                image=frame.to_image()
                pts.append(frame.pts)
                hashes.append(hashlib.sha256(image.tobytes()).hexdigest())
                full.paste(image.resize((160,90),Image.Resampling.BILINEAR),(k%12*160,k//12*90))
                if k in samples:
                    j=samples.index(k)
                    feet=image.crop((360,480,1360,1080)).resize((400,240),Image.Resampling.LANCZOS)
                    close.paste(feet,(j%3*400,j//3*240))
            assert len(pts)==count
            frames=root/(key+".jpg")
            zoom=root/(key+"-feet.png")
            for target,image,fmt in [(frames,full,"JPEG"),(zoom,close,"PNG")]:
                import io
                payload=io.BytesIO()
                image.save(payload,format=fmt,quality=95)
                if not target.exists():
                    with target.open('xb') as out_file:out_file.write(payload.getvalue())
                assert target.read_bytes()==payload.getvalue()
            shots[key]=dict(pts=pts, pixels=hashes, viewport=[0,0,1920,1080], review=frames.name, sheet=sha(frames),
                            detail=zoom.name,detailSha=sha(zoom),detailOrigin=[360,480],detailPts=[pts[j] for j in samples],
                            notes=note,rangeSeconds=[a,z])
            print(key,len(pts),len(set(hashes)),pts[0],pts[-1])
    assert len(set(t for shot in shots.values() for t in shot["pts"]))==sum(len(s["pts"]) for s in shots.values())
    store(out,dict(**identity,shots=shots,selected=False,publicApproval=False))
    print(out,sha(out))

if __name__=="__main__":
    inspect()
