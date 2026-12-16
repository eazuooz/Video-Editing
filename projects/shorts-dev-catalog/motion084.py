"""Find clean intervals. Do not pass isolated glimpses or reaction cutaways into a game shot."""
from series import *
from scan084 import cadence
from PIL import Image,ImageDraw
import av
from fractions import Fraction

# Gaps are excluded from the selection. Decode every native frame within each range.
from timing084 import stamp
WINDOWS = [(first + j*60, first + (j+1)*60) for first, seconds in
           [(11736, 3), (11976, 3), (12300, 3), (16230, 4), (30588, 5), (37080, 5)]
           for j in range(seconds)]


def observe():
    root=Q/'084'
    overview=root/'overview-d4bc2a537a5f9b7e/times.json'
    assert sha(overview)=='5c1e9a59e37b77d24c99b1ae938b7c98d09c1fa3cb373d5a6997f915390217a6'
    report=read(overview)
    assert all(sha(overview.parent/name)==digest for name,digest in report['pages'].items())
    draft=P/'trials/084-lead.json'
    assert sha(draft)=='8fd2e0007201d1f05afb4f9b0e5d53865daaa7bcf9f334489af6dd1f273e9b15'
    folder=D/'game'/read(draft)['id']
    ev=read(folder/'evidence.json')
    video=folder/ev['name']
    assert ev['license'].startswith('Creative Commons Attribution') and ev['sha256']==sha(video)==report['source']
    assert cadence(video)==report['clock']
    key=sha(Path(__file__))
    dst=root/('motion-'+key[:16])
    assert not dst.exists()
    with reserve('motion-084'),av.open(str(video))as mov:
        stream,=mov.streams
        assert stream.time_base==Fraction(1,1000) and stream.base_rate==60
        stream.thread_count=2
        dst.mkdir()
        pages={}
        for j,(a,b) in enumerate(WINDOWS):
            sheet=Image.new('RGB',(6*202,134*(((b-a)+5)//6)),'#12243a')
            draw=ImageDraw.Draw(sheet)
            start=stamp(a)
            if j==0 or a!=WINDOWS[j-1][1]:
                mov.seek(start,stream=stream)
                cursor=mov.decode(stream)
            samples=[]
            for pos in range(b-a):
                timestamp=stamp(a+pos)
                frame=next(f for f in cursor if f.pts>=timestamp)
                assert timestamp==frame.pts
                samples.append(frame.pts)
                x,y=pos%6*202,pos//6*134
                sheet.paste(frame.to_image().resize((202,114),Image.Resampling.LANCZOS),(x,y))
                draw.text((x+3,y+115),str(a+pos))
            f=dst/f'{j:02}.jpg'
            sheet.save(f,quality=94)
            pages[f.name]=dict(rangeFrames=[a,b],pts=samples,sha256=sha(f))
        store(dst/'study.json',dict(source=ev['sha256'],draft=sha(draft),survey=sha(overview),rate=60,driver=key,pages=pages,selected=False))
        print(dst,sha(dst/'study.json'),sum(len(p['pts'])for p in pages.values()))
if __name__=='__main__':observe()
