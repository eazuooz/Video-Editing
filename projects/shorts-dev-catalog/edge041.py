"""Widen the left margin of the second shot without changing any source instant."""
from series import Q,D,reserve,read,sha,store
from pathlib import Path
from PIL import Image,ImageDraw
import av,hashlib

def review():
    base=Q/'041'
    original=base/'actions-e7485ffb9915eb14.json'
    assert sha(original)=='2c81ef9af80950e402a2cc4c20b091b5af360a539ca4e78e4d3e0faa63f2c577'
    first=read(original)
    source=D/'game/c3IbaEYVUbY/game.mp4'
    assert sha(source)==first['source']
    before=first['shots']['G2']
    pts=before['pts']
    out=base/('edge-'+sha(Path(__file__))[:16]+'.json')
    sheet=out.with_suffix('.G2.jpg')
    if out.exists():
        assert read(out)['original']==sha(original) and sha(sheet)==read(out)['sheet']
        return
    tiles=Image.new('RGB',(1440,160*((len(pts)+9)//10)))
    label=ImageDraw.Draw(tiles)
    hashes=[]
    with reserve('corner041-edge'),av.open(str(source)) as movie:
        stream=movie.streams.video[0]
        stream.thread_count=2
        assert str(stream.time_base)=='1/1000'
        movie.seek(pts[0],stream=stream)
        for frame in movie.decode(stream):
            if frame.pts<pts[0]:continue
            if frame.pts>pts[-1]:break
            i=len(hashes)
            assert frame.pts==pts[i]
            full=frame.to_image()
            assert hashlib.sha256(full.crop((840,0,1920,1080)).tobytes()).hexdigest()==before['pixels'][i]
            crop=full.crop((655,0,1735,1080))
            hashes.append(hashlib.sha256(crop.tobytes()).hexdigest())
            x,y=i%10*144,i//10*160
            tiles.paste(crop.resize((144,144),Image.Resampling.LANCZOS),(x,y))
            label.text((x+4,y+144),str(frame.pts))
    assert len(hashes)==len(pts)
    with sheet.open('xb') as fp:tiles.save(fp,quality=97)
    store(out,dict(original=sha(original),source=sha(source),driver=sha(Path(__file__)),shot='G2',
                   pts=pts,viewport=[655,0,1080,1080],pixels=hashes,sheet=sha(sheet)))
    print(out,sha(out))
if __name__=='__main__':review()
