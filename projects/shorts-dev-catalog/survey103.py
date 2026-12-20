"""Inspect the original presentation timestamps. Duplicate packet times remain in the evidence."""
from series import P, D, Q, sha, reserve, store
from pathlib import Path
from ascent103 import check_source, destination, lead, source
import json


def survey():
    import av
    from fractions import Fraction
    from PIL import Image
    from io import BytesIO
    import hashlib
    proof=check_source()
    assert sha(destination/'game.mp4')==proof['sha256'] and sha(destination/'evidence.json')==sha(source/'evidence.json')
    code=sha(Path(__file__))
    base=Q/'103'/('ascent-'+code[:16])
    record=base/'contacts.json'
    assert not record.exists()
    cuts=[(151,163),(174,186),(201,213),(224,236),(238,250),(264,276)]
    with av.open(str(destination/'game.mp4')) as src:
        stream, = src.streams
        pts=sorted(x.pts for x in src.demux(stream) if x.pts is not None)
    index=hashlib.sha256(json.dumps(pts).encode()).hexdigest()
    assert index=='d9b0f9c11e3c453ab34c43b873ece571b2ad6f5316bc1f4089120c096ebdfc8f'
    with reserve('game-observation'), av.open(str(destination/'game.mp4')) as media:
        base.mkdir(exist_ok=True)
        video,=media.streams
        assert video.type=='video' and (video.width,video.height)==(1920,1080)
        assert video.time_base==Fraction(1,90000) and video.average_rate==30 and video.start_time==0
        video.thread_count=2
        pages=[]
        for start,end in cuts:
            target=[x for x in pts if start*90000<=x<end*90000]
            assert len(target)==360
            # Decode through a preceding keyframe so a duplicate at the left edge is not dropped.
            media.seek((start-2)*90000,stream=video,backward=True)
            gaps=[(i,(b-a)//3000) for i,(a,b) in enumerate(zip(target,target[1:]),1) if b-a!=3000]
            assert all(b-a in (0,3000,6000) for a,b in zip(target,target[1:]))
            assert sum(step==0 for _,step in gaps)==sum(step==2 for _,step in gaps)
            page=Image.new('RGB',(4*416,6*234))
            pics=[]
            count=0
            decoded=[]
            for frame in media.decode(video):
                if frame.pts<start*90000:continue
                decoded.append(frame.pts)
                if count%15==0:
                    assert frame.pts==(start*30+count)*3000
                    i=len(pics)
                    rgb=frame.to_image()
                    page.paste(rgb.resize((416,234),Image.Resampling.LANCZOS),(416*(i%4),234*(i//4)))
                    pics.append([frame.pts,hashlib.sha256(rgb.tobytes()).hexdigest()])
                count+=1
                if count==30*(end-start):break
            # B pictures around each duplicate can arrive in a different order. Retain both orders.
            assert len(pics)==24 and count==360 and sorted(decoded)==target
            deviations=[(i,t) for i,t in enumerate(decoded) if t!=start*90000+i*3000]
            assert len(deviations)==len(gaps)//2 and all((t-start*90000)//3000-i in (-1,-2,-4) for i,t in deviations)
            binary=BytesIO()
            page.save(binary,format='JPEG',quality=93,subsampling=0)
            dest=base/f'{start}.jpg'
            if not dest.exists():
                with dest.open('xb') as out:out.write(binary.getvalue())
            assert sha(dest)==hashlib.sha256(binary.getvalue()).hexdigest()
            pages.append(dict(path=dest.name,sha256=sha(dest),start=start,stop=end,ptsRgb=pics,decoded=count,decodedPts=decoded,intervals=gaps,offGrid=deviations))
        store(record,dict(source=proof['sha256'],lead=sha(lead),method=code,scale=90000,indexSha=index,packetCount=len(pts),pages=pages,
            publicUseConfirmed=False,selected=False,continuousPlayback=False,videoComplete=False))
    print(record,sha(record))


if __name__=='__main__':
    survey()
