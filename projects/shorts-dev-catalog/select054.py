"""Trace bright and dark silhouettes on the recorded Ori footage clock."""
from series import D, Q, P, sha, read, reserve, store
from pathlib import Path
from PIL import Image
from fractions import Fraction
import hashlib
import av

# Seconds in the silent licensed game source. End is exclusive.
windows = read(P/'trials/054-light-survey.json')['windows']
focus={'G1':(730,285),'G2':(500,300),'G3':(440,406),'G4':(270,310),'G5':(560,384),'G6':(620,276)}

def inspect():
    report = P/"trials/054-light-survey.json"
    assert sha(report) == "c4dc9075b4918e8b5c52e8c520181771add9ae8c19c721b169c7070da34ec76b"
    data = read(report)
    source = data["source"]
    base = Q/"054"
    folder = D/"game"/source["id"]
    movie = folder/source["name"]
    assert sha(folder/"evidence.json") == data["metadata"] and sha(movie)==source["sha256"]
    name = sha(Path(__file__))
    root = base/("light-detail-"+name[:16])
    assert {k:list(v) for k,v in windows.items()}==data['windows']
    previous = [p for p in (P/"plans").glob("*.json")
                if p.stem.isdigit() and int(p.stem)<54 and read(p)["clip"]==source["id"]]
    assert {str(int(p.stem)) for p in previous}==set(data['previous'])=={'15'}
    for prior in previous:
        old=data['previous'][str(int(prior.stem))]
        assert sha(prior)==old['plan']
        assert all(l>=b or r<=a for l,r,_ in windows.values() for a,b in old['ranges'])
    assert sha(P/'trials/054-light-candidates.json')==data['candidates']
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
    with reserve("footage-054"), av.open(str(movie)) as f:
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
            origin=focus[key]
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
                            detail=zoom.name,detailSha=sha(zoom),detailOrigin=list(origin),detailPts=[pts[j] for j in samples],
                            notes=note,rangeSeconds=[a,z])
            print(key,len(pts),len(set(hashes)),pts[0],pts[-1])
    assert len(set(t for shot in shots.values() for t in shot["pts"]))==sum(len(s["pts"]) for s in shots.values())
    store(out,dict(**identity,shots=shots,selected=False,publicApproval=False))
    print(out,sha(out))

if __name__=="__main__":
    inspect()
