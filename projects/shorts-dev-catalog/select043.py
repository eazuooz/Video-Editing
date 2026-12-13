"""Check all 720 frames of the four independent ocean windows once."""
from survey043 import *
import survey043,coast043
from PIL import Image,ImageDraw
from pathlib import Path
def select():
    dest=Q/'043'/'selected-v1.json'
    modules=[survey043,coast043,survey043,coast043]
    data={m:m.examine()for m in set(modules)}
    scan=dict(input=data[survey043]['input'])
    assert data[coast043]['input']['source']==scan['input']['source']
    picks=read(P/'trials/043-ocean-screening.json')['candidates']
    assert picks==['G1','bow','G4','wake']
    if dest.exists():
        prior=read(dest)
        assert prior['source']==scan['input']['source'] and prior['method']==sha(Path(__file__))
        return
    result={}
    for i,(m,pick) in enumerate(zip(modules,picks,strict=True),1):
        name='G'+str(i)
        entry=data[m]['candidates'][pick]
        path=out/(name+'.frames.jpg')
        assert sha(m.out/(pick+'.jpg'))==entry['sheet']
        img=Image.new('RGB',(12*144,15*81))
        pixels=[]
        with av.open(str(root/'game.mp4')) as media:
            s=media.streams.video[0]
            s.thread_count=2
            media.seek(entry['pts'][0],stream=s)
            frames=media.decode(s)
            for j,t in enumerate(entry['pts']):
                frame=next(f for f in frames if f.pts>=t)
                assert frame.pts==t
                thumb=frame.reformat(width=320,height=180,format='rgb24').to_image()
                assert hashlib.sha256(thumb.tobytes()).hexdigest()==entry['rgb320'][j]
                pic=frame.to_image()
                pixels.append(hashlib.sha256(pic.tobytes()).hexdigest())
                img.paste(thumb.resize((144,81)),(j%12*144,j//12*81))
        assert len(set(pixels))==len(pixels)==180
        if not path.exists():img.save(path,quality=94)
        result[name]=dict(pts=entry['pts'],pixels=pixels,sheet=sha(path),review=path.relative_to(dest.parent).as_posix(),viewport=[0,0,1920,1080])
    store(dest,dict(source=scan['input']['source'],shots=result,method=sha(Path(__file__)),scan=sha(out/'scan.json'),coast=sha(coast043.out/'scan.json'),publicApproval=False))
    print(sha(dest))
if __name__=='__main__':select()
