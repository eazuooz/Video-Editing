"""Find clean intervals. Do not pass isolated glimpses or reaction cutaways into a game shot."""
from series import *
from scan083 import cadence
from PIL import Image,ImageDraw
import av
from fractions import Fraction

# Native indices at 25 fps. Keep the fences and moving collector together.
WINDOWS=[(a,a+60)for a in (244,714,774,834,894,954,1248,1308,1385,1445)]


def observe():
    root=Q/'083'
    overview=root/'overview-e7d2c8e7328d5870/times.json'
    assert sha(overview)=='be8186b533bf25c1ecdfa107989503bafeea247d6748968749d84061902f19f8'
    report=read(overview)
    assert all(sha(overview.parent/name)==digest for name,digest in report['pages'].items())
    draft=P/'trials/083-lead-d.json'
    assert sha(draft)=='33243c92262616302c23f7703c3f55cc9c133faf498c135d6c5416d3275a78cf'
    folder=D/'game'/read(draft)['id']
    ev=read(folder/'evidence.json')
    video=folder/ev['name']
    assert ev['license'].startswith('Creative Commons Attribution') and ev['sha256']==sha(video)==report['source']
    assert cadence(video)==report['clock']
    key=sha(Path(__file__))
    dst=root/('motion-'+key[:16])
    assert not dst.exists()
    with reserve('motion-083'),av.open(str(video))as mov:
        stream,=mov.streams
        assert stream.time_base==Fraction(1,12800) and stream.base_rate==25
        stream.thread_count=2
        dst.mkdir()
        pages={}
        for j,(a,b) in enumerate(WINDOWS):
            sheet=Image.new('RGB',(6*202,134*(((b-a)+5)//6)),'#12243a')
            draw=ImageDraw.Draw(sheet)
            start=a*512
            mov.seek(start,stream=stream)
            cursor=mov.decode(stream)
            samples=[]
            for pos in range(b-a):
                timestamp=start+512*pos
                frame=next(f for f in cursor if f.pts>=timestamp)
                assert timestamp==frame.pts
                samples.append(frame.pts)
                x,y=pos%6*202,pos//6*134
                sheet.paste(frame.to_image().crop((480,540,1440,1080)).resize((202,114),Image.Resampling.LANCZOS),(x,y))
                draw.text((x+3,y+115),str(frame.pts//512))
            f=dst/f'{j:02}.jpg'
            sheet.save(f,quality=94)
            pages[f.name]=dict(rangeFrames=[a,b],pts=samples,sha256=sha(f))
        store(dst/'study.json',dict(source=ev['sha256'],draft=sha(draft),survey=sha(overview),rate=25,driver=key,pages=pages,selected=False))
        print(dst,sha(dst/'study.json'),sum(len(p['pts'])for p in pages.values()))
if __name__=='__main__':observe()
