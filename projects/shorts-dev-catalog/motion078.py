"""Find clean intervals. Do not pass isolated glimpses or reaction cutaways into a game shot."""
from series import *
from overview078 import cadence
from PIL import Image,ImageDraw
import av
from fractions import Fraction

# Observe doorways, camera turns, window crossings and changes in room visibility.
WINDOWS=[(12,31),(94,123),(194,206),(213,231),(258,269),(293,314),(315,339),
         (340,363),(385,406),(432,451),(571,592),(660,682),(730,742),(1086,1110),(1247,1269)]
def observe():
    root=Q/'078'
    overview=root/'overview-11b330a996d89964/times.json'
    assert sha(overview)=='a99736f63858d6f7271360c18f112fb689c57e2a2112294c0573ae418fb36ac4'
    report=read(overview)
    draft=P/'trials/078-source-clean.json'
    assert sha(draft)=='1e6b155e6fe91c7ad7047c3e07d0187cca049dae6ef15022f63e866f714be91d'
    folder=D/'game'/read(draft)['id']
    ev=read(folder/'evidence.json')
    video=folder/ev['name']
    assert ev['license'].startswith('Creative Commons Attribution') and ev['sha256']==sha(video)==report['source']
    assert cadence(video)==report['clock']
    key=sha(Path(__file__))
    dst=root/('motion-'+key[:16])
    assert not dst.exists()
    with reserve('motion-078'),av.open(str(video))as mov:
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
