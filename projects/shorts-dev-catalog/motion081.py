"""Find clean intervals. Do not pass isolated glimpses or reaction cutaways into a game shot."""
from series import *
from scan081 import cadence
from PIL import Image,ImageDraw
import av
from fractions import Fraction

# Observe every fifth original frame. The figure below each image is the original frame index.
WINDOWS=[(0,7),(11,18),(24,31),(38,45),(62,69),(96,103),(112,119),(167,174)]
def observe():
    root=Q/'081'
    overview=root/'overview-4c59b007a18bec53/times.json'
    assert sha(overview)=='b9ea436f372869c0264be807a3de3c847268393226346f07795d362048a14faf'
    report=read(overview)
    draft=P/'trials/081-source-clean-v2.json'
    assert sha(draft)=='843f1e453c9e0621389d526b6f5794141e67ca6cad44b05b2a133a19ed12348e'
    folder=D/'game'/read(draft)['id']
    ev=read(folder/'evidence.json')
    video=folder/ev['name']
    assert ev['license'].startswith('Creative Commons Attribution') and ev['sha256']==sha(video)==report['source']
    assert cadence(video)==report['clock']
    key=sha(Path(__file__))
    dst=root/('motion-'+key[:16])
    assert not dst.exists()
    with reserve('motion-081'),av.open(str(video))as mov:
        stream,=mov.streams
        assert stream.time_base==Fraction(1,15360) and stream.base_rate==30
        stream.thread_count=2
        dst.mkdir()
        pages={}
        for j,(a,b) in enumerate(WINDOWS):
            sheet=Image.new('RGB',(6*202,134*(((b-a)*6+5)//6)),'#12243a')
            draw=ImageDraw.Draw(sheet)
            start=a*15360
            mov.seek(start,stream=stream)
            cursor=mov.decode(stream)
            samples=[]
            for pos in range((b-a)*6):
                timestamp=start+2560*pos
                frame=next(f for f in cursor if f.pts>=timestamp)
                assert timestamp==frame.pts
                samples.append(frame.pts)
                x,y=pos%6*202,pos//6*134
                sheet.paste(frame.to_image().resize((202,114),Image.Resampling.LANCZOS),(x,y))
                draw.text((x+3,y+115),str(frame.pts//512))
            f=dst/f'{j:02}.jpg'
            sheet.save(f,quality=94)
            pages[f.name]=dict(rangeSeconds=[a,b],pts=samples,sha256=sha(f))
        store(dst/'study.json',dict(source=ev['sha256'],draft=sha(draft),survey=sha(overview),driver=key,pages=pages,selected=False))
        print(dst,sha(dst/'study.json'),sum(len(p['pts'])for p in pages.values()))
if __name__=='__main__':observe()
