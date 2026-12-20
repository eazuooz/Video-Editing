"""Visual shortlist from the original timecode. Preserve duplicates at the source, never interpolate."""
import av
from PIL import Image, ImageDraw
from series import P,D,Q,sha,read,reserve,store
from fractions import Fraction

# Source frame intervals. Several cross scene changes intentionally, to locate edits.
candidates = {
    'impact': (348, 510), 'net': (1524, 1710), 'red': (4908, 5160),
    'kerb': (6060, 6258), 'gravel': (6336, 6528), 'loss': (6684, 6900),
    'bank': (7344, 7488), 'wheel': (7470, 7680), 'axle': (8034, 8370)
}


def inspect():
    base=Q/'100'
    overview=base/'overview-14fc3ddd2628e8da/times.json'
    assert sha(overview)=='d8930e78d3ff21ae42004b9095f4ede66f76e84bda1d538e4f20cd11f7a86fd1'
    source=D/'game/FPX2qRQAnBo/game.mp4'
    info=read(overview)
    assert sha(source)==info['source']
    assert all(sha(overview.parent/p)==sig for p,sig in info['pages'].items())
    assert all(read(path).get('clip')!='FPX2qRQAnBo' for path in (P/'plans').glob('*.json') if path.stem!='100')
    ticks=info['original']
    assert len(ticks)==8550 and all(abs(i*100-t*3)<=2 for i,t in enumerate(ticks))
    out=base/('roads-'+sha(P/'roads100.py')[:16])
    out.mkdir()
    pages={}
    with av.open(str(source)) as file:
        s,=file.streams
        assert s.time_base==Fraction(1,1000) and s.base_rate==30 and (s.width,s.height)==(1920,1080)
        s.thread_count=2
        for name,(a,b) in candidates.items():
            wanted=list(range(a,b,6))
            file.seek(ticks[a],stream=s,backward=True)
            frames=file.decode(s)
            page=Image.new('RGB',(5*288,180*((len(wanted)+4)//5)),'#0C1B2B')
            draw=ImageDraw.Draw(page)
            for j,i in enumerate(wanted):
                frame=next(f for f in frames if f.pts>=ticks[i])
                assert frame.pts==ticks[i]
                x=j%5*288; y=j//5*180
                page.paste(frame.to_image().resize((288,162),Image.Resampling.LANCZOS),(x,y))
                draw.text((x+6,y+163),f'{i}     {frame.pts/1000:.3f} s')
            dest=out/(name+'.jpg')
            page.save(dest,quality=96)
            pages[name]=dict(path=dest.name,sha256=sha(dest),indices=wanted)
    store(out/'sample.json',dict(method=sha(P/'roads100.py'),source=info['source'],overview=sha(overview),pages=pages))
    print(out.name,len(pages),sum(len(v['indices'])for v in pages.values()))


if __name__=='__main__':
    with reserve('roads-100'):
        inspect()
