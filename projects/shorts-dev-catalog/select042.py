"""Check all 720 frames of the four independent replay windows once."""
from survey042 import *
from PIL import Image,ImageDraw
from pathlib import Path
def select():
    dest=Q/'042'/'selected-v1.json'
    scan=examine()
    if dest.exists():
        prior=read(dest)
        assert prior['source']==scan['input']['source'] and prior['method']==sha(Path(__file__))
        return
    result={}
    for name,entry in scan['candidates'].items():
        path=out/(name+'.frames.jpg')
        assert sha(out/(name+'.jpg'))==entry['sheet']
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
    store(dest,dict(source=scan['input']['source'],shots=result,method=sha(Path(__file__)),scan=sha(out/'scan.json'),publicApproval=False))
    print(sha(dest))
if __name__=='__main__':select()
