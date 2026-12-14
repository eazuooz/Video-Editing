"""Confirm both upper cards survive the mobile crop before locking 046."""
from series import D, P, Q, read, sha, reserve, store
from PIL import Image
import av
import hashlib

base = Q/'046'
study = base/'symbols-9737dab72390aa7f/frames.json'
views = {'G1':(426,485,900,460), 'G2':(442,355,980,500),
         'G3':(568,0,820,410), 'G4':(439,445,992,506)}

def audit():
    assert sha(study)=='d976b90e06d595d925aa4454f0ca016caed58437a6f17573a23b8560f9aa9b31'
    data=read(study)
    origin=D/'game'/'QA1nTTxS46w'/'game.mp4'
    assert sha(origin)==data['source']
    out=base/('detail-'+sha(P/'detail046.py')[:16]+'.json')
    image=out.with_suffix('.png')
    if out.exists():
        assert read(out)['sheet']==sha(image)
        return
    assert not image.exists()
    panel=Image.new('RGB',(2*375,8*198))
    with reserve('detail-046'),av.open(str(origin)) as f:
        stream=f.streams.video[0]
        stream.thread_count=2
        assert str(stream.time_base)=='1/15360'
        for i,(key,(x,y,w,h)) in enumerate(views.items()):
            s=data['shots'][key]
            f.seek(s['pts'][0],stream=stream)
            hits=[]
            for frame in f.decode(stream):
                if frame.pts not in s['detailPts']:
                    continue
                rgb=frame.to_image()
                assert hashlib.sha256(rgb.tobytes()).hexdigest()==s['pixels'][s['pts'].index(frame.pts)]
                stamp=rgb.crop((x,y,x+w,y+h)).resize((375,round(375*h/w)),Image.Resampling.LANCZOS)
                panel.paste(stamp,((len(hits)%2)*375,(i*2+len(hits)//2)*198))
                hits.append(frame.pts)
                if hits==s['detailPts']:
                    break
            assert hits==s['detailPts']
    with image.open('xb') as w:panel.save(w,format='PNG')
    store(out,dict(source=sha(study),driver=sha(P/'detail046.py'),views=views,sheet=sha(image),fullEdit=False))
    print(out)

if __name__=='__main__':
    audit()
