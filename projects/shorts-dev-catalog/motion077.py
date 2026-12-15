"""Find clean intervals. Do not pass isolated glimpses or reaction cutaways into a game shot."""
from series import *
from second077 import cadence
from PIL import Image,ImageDraw
import av
from fractions import Fraction

# Compare side view, stop, departure and sustained motion before selecting hair close-ups.
WINDOWS=[(1,13),(13,27),(38,50),(50,65),(84,98),(98,110),(110,126),(126,141),(155,169),(169,184),(184,197),(228,249)]
def observe():
    root=Q/'077'
    overview=root/'overview-2a80c26a93e8dbb3/times.json'
    assert sha(overview)=='158326ecbcc85154d1bad7620263cfc9583c233659593d49e0eb7639930179d8'
    report=read(overview)
    draft=P/'trials/077-source-b.json'
    assert sha(draft)=='bcf98404481f53e924997e5355e7ae8429f0cea5cfd024bbb5fe92158573a1f9'
    folder=D/'game'/read(draft)['id']
    ev=read(folder/'evidence.json')
    video=folder/ev['name']
    assert ev['license'].startswith('Creative Commons Attribution') and ev['sha256']==sha(video)==report['source']
    assert cadence(video)==report['clock']
    key=sha(Path(__file__))
    dst=root/('motion-'+key[:16])
    assert not dst.exists()
    with reserve('motion-077'),av.open(str(video))as mov:
        stream,=mov.streams
        assert stream.time_base==Fraction(1,15360) and stream.base_rate==Fraction(60)
        stream.thread_count=2
        dst.mkdir()
        pages={}
        for j,(a,b) in enumerate(WINDOWS):
            sheet=Image.new('RGB',(6*202,134*((b-a+2)//3)),'#12243a')
            draw=ImageDraw.Draw(sheet)
            start=a*15360
            mov.seek(start,stream=stream)
            cursor=mov.decode(stream)
            samples=[]
            for pos in range((b-a)*2):
                timestamp=start+7680*pos
                frame=next(f for f in cursor if f.pts>=timestamp)
                assert frame.pts==timestamp
                samples.append(frame.pts)
                x,y=pos%6*202,pos//6*134
                sheet.paste(frame.to_image().resize((202,114),Image.Resampling.LANCZOS),(x,y))
                draw.text((x+3,y+115),str(a+pos/2))
            f=dst/f'{j:02}.jpg'
            sheet.save(f,quality=94)
            pages[f.name]=dict(rangeSeconds=[a,b],pts=samples,sha256=sha(f))
        store(dst/'study.json',dict(source=ev['sha256'],draft=sha(draft),survey=sha(overview),driver=key,pages=pages,selected=False))
        print(dst,sha(dst/'study.json'),sum(len(p['pts'])for p in pages.values()))
if __name__=='__main__':observe()
