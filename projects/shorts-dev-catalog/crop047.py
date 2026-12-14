"""Check first and last frames with four intermediate walking poses at phone size."""
from series import D, P, Q, read, sha, reserve, store
from PIL import Image
import av
import hashlib

base = Q/'047'
study = base/'walk-3ea5351ad1b86a4e/frames.json'
views = {'G1':(580,236,1160,590), 'G2':(727,272,972,496),
         'G3':(310,120,1080,548)}


def audit():
    assert sha(study)=='6260f900322020c28c658f8c731169f9bc37696428de9f5c4825d37dc389e4bf'
    data=read(study)
    origin=D/'game'/'F61QQwHRRrE'/'game.mp4'
    assert sha(origin)==data['source']
    out=base/('crop-'+sha(P/'crop047.py')[:16]+'.json')
    image=out.with_suffix('.png')
    if out.exists():
        assert read(out)['sheet']==sha(image)
        return
    assert not image.exists()
    panel=Image.new('RGB',(2*375,9*198))
    with reserve('crop-047'),av.open(str(origin)) as f:
        stream=f.streams.video[0]
        stream.thread_count=2
        assert str(stream.time_base)=='1/15360'
        for i,(key,(x,y,w,h)) in enumerate(views.items()):
            s=data['shots'][key]
            f.seek(s['pts'][0],stream=stream)
            times=[s['pts'][0],*s['detailPts'],s['pts'][-1]]
            hits=[]
            for frame in f.decode(stream):
                if frame.pts>times[-1]: break
                if frame.pts not in times:
                    continue
                rgb=frame.to_image()
                assert hashlib.sha256(rgb.tobytes()).hexdigest()==s['pixels'][s['pts'].index(frame.pts)]
                stamp=rgb.crop((x,y,x+w,y+h)).resize((375,round(375*h/w)),Image.Resampling.LANCZOS)
                panel.paste(stamp,((len(hits)%2)*375,(i*3+len(hits)//2)*198))
                hits.append(frame.pts)
                if hits==times:
                    break
            assert hits==times
    with image.open('xb') as w:panel.save(w,format='PNG')
    store(out,dict(source=sha(study),driver=sha(P/'crop047.py'),views=views,sheet=sha(image),fullEdit=False))
    print(out)

if __name__=='__main__':
    audit()
