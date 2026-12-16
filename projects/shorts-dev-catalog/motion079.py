"""Find clean intervals. Do not pass isolated glimpses or reaction cutaways into a game shot."""
from series import *
from overview079 import cadence
from PIL import Image,ImageDraw
import av
from fractions import Fraction

# Compare decoration movement, contact with a target and the finish on the native clock.
WINDOWS=[(17, 29), (142, 159), (162, 178), (204, 221), (298, 309), (322, 332), (537, 558), (560, 581), (677, 690), (706, 718), (749, 764), (810, 826), (840, 854), (866, 879), (887, 897)]
def observe():
    root=Q/'079'
    overview=root/'overview-a1bbef8c8693804a/times.json'
    assert sha(overview)=='3bae51dc0dd6e0670415e922db2d66b7b964c51a33c05533ce3c09eadfb37c39'
    report=read(overview)
    draft=P/'trials/079-source-clean.json'
    assert sha(draft)=='86e07750bf5aff149932bd073db16b3ff9df51b081568213de74659f367b3660'
    folder=D/'game'/read(draft)['id']
    ev=read(folder/'evidence.json')
    video=folder/ev['name']
    assert ev['license'].startswith('Creative Commons Attribution') and ev['sha256']==sha(video)==report['source']
    assert cadence(video)==report['clock']
    key=sha(Path(__file__))
    dst=root/('motion-'+key[:16])
    assert not dst.exists()
    with reserve('motion-079'),av.open(str(video))as mov:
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
