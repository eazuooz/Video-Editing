"""Find clean intervals. Do not pass isolated glimpses or reaction cutaways into a game shot."""
from series import *
from overview074 import cadence
from PIL import Image,ImageDraw
import av
from fractions import Fraction

# Compare the drawn line, camera travel and the motion of separated stone.
WINDOWS=[(112,132),(152,173),(216,245),(270,300),(319,336),(372,386),(396,428),
         (458,498),(535,550),(572,590),(611,625),(720,740),(791,807),(907,933)]
def observe():
    root=Q/'074'
    overview=root/'overview-fbe3b9aad6b231c0/times.json'
    assert sha(overview)=='4364753b0e5455488f46279551d2ad2a1ea835c60d31e52990b89f4bb8a32e98'
    report=read(overview)
    draft=P/'trials/074-source-clean.json'
    assert sha(draft)=='a39fe11d25f904d9beb0c1247b8cebb4052a31375b00e7a3b8fa1a1de1122711'
    folder=D/'game'/read(draft)['id']
    ev=read(folder/'evidence.json')
    video=folder/ev['name']
    assert ev['license'].startswith('Creative Commons Attribution') and ev['sha256']==sha(video)==report['source']
    assert cadence(video)==report['clock']
    key=sha(Path(__file__))
    dst=root/('motion-'+key[:16])
    assert not dst.exists()
    with reserve('motion-074'),av.open(str(video))as mov:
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
