"""Select non-overlapping source ranges. Inspect each endpoint at phone width."""
from series import D, P, Q, read, sha, reserve, store
from PIL import Image
import av
import hashlib

base = Q/'048'
study = base/'steps-fdca3291d5eda5f8/frames.json'
views = {'G1':(286,473,1064,580), 'G2':(315,484,1030,596), 'G3':(306,450,1130,630)}
intervals={'G1':(195500,198550),'G2':(198550,200600),'G3':(203900,206500)}

def audit():
    assert sha(study)=='da997c0b57fb90f073fead1e04f54024df45312f03e6f0cb33f48dddf9a32364'
    data=read(study)
    origin=D/'game'/'r0vN-OXFdhs'/'game.mp4'
    assert sha(origin)==data['source']
    method=sha(P/'crop048.py')
    out=base/('crop-'+method[:16]+'.json')
    image=out.with_suffix('.png')
    if out.exists():
        assert read(out)['sheet']==sha(image) and read(out)['driver']==method
        print(out,sha(out))
        return
    assert not image.exists()
    panel=Image.new('RGB',(2*375,9*220))
    lookup = {}
    for shot in data['shots'].values():
        assert sha(study.parent/shot['review'])==shot['sheet']
        for t,h in zip(shot['pts'],shot['pixels'],strict=True):
            assert t not in lookup
            lookup[t]=h
    shots={}
    with reserve('crop-048'),av.open(str(origin)) as f:
        stream=f.streams.video[0]
        stream.thread_count=2
        assert str(stream.time_base)=='1/1000'
        for i,(key,(x,y,w,h)) in enumerate(views.items()):
            start,stop=intervals[key]
            pts=[t for t in sorted(lookup) if start<=t<stop]
            assert pts==[start+round(k*1000/60) for k in range(round((stop-start)*60/1000))]
            times=[pts[round((len(pts)-1)*j/5)] for j in range(6)]
            f.seek(start,stream=stream)
            hits=[]
            for frame in f.decode(stream):
                if frame.pts>=stop:break
                if frame.pts not in times:continue
                rgb=frame.to_image()
                assert hashlib.sha256(rgb.tobytes()).hexdigest()==lookup[frame.pts]
                stamp=rgb.crop((x,y,x+w,y+h)).resize((375,round(375*h/w)),Image.Resampling.LANCZOS)
                panel.paste(stamp,(len(hits)%2*375,(i*3+len(hits)//2)*220))
                hits.append(frame.pts)
            assert hits==times
            shots[key]=dict(pts=pts,pixels=[lookup[t]for t in pts],rangeSeconds=[start/1000,stop/1000],
                viewport=[0,0,1920,1080],crop=[x,y,w,h],detailPts=times,review=image.name)
    with image.open('xb') as log:panel.save(log,format='PNG')
    for entry in shots.values():entry.update(sheet=sha(image))
    store(out,dict(source=sha(origin),survey=sha(study),driver=method,views=views,scale=1000,shots=shots,sheet=sha(image),fullEdit=False))
    print(out,sha(out))

if __name__=='__main__':
    audit()
