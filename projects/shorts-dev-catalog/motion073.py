"""Find clean intervals. Do not pass isolated glimpses or reaction cutaways into a game shot."""
from series import *
from overview073 import cadence
from PIL import Image,ImageDraw
import av
from fractions import Fraction

# Review before and after simulation starts, including interruptions by the editor.
WINDOWS=[(102,116),(220,234),(304,319),(348,361),(511,523),(554,565),
         (597,618),(627,657),(825,845),(956,965),(1051,1069),(1122,1135),(1146,1179)]
def observe():
    root=Q/'073'
    overview=root/'overview-66b9bac485f331e6/times.json'
    assert sha(overview)=='92353bcd1db902b800901a902169ab38d58fa9b3f881d16442e5404464a474d0'
    report=read(overview)
    draft=P/'drafts/073-mechanism-study.json'
    assert sha(draft).startswith('543b6999bd31') and read(draft)['model']==sha(P/'pennant073.py')
    folder=D/'game'/read(draft)['candidate']
    ev=read(folder/'evidence.json')
    video=folder/ev['name']
    assert ev['license'].startswith('Creative Commons Attribution') and ev['sha256']==sha(video)==report['source']
    assert cadence(video)==report['clock']
    key=sha(Path(__file__))
    dst=root/('motion-'+key[:16])
    assert not dst.exists()
    with reserve('motion-073'),av.open(str(video))as mov:
        stream,=mov.streams
        assert stream.time_base==Fraction(1,30000) and stream.base_rate==Fraction(30000,1001)
        stream.thread_count=2
        dst.mkdir()
        pages={}
        for j,(a,b) in enumerate(WINDOWS):
            sheet=Image.new('RGB',(6*202,134*((b-a+2)//3)),'#12243a')
            draw=ImageDraw.Draw(sheet)
            start=a*30000
            mov.seek(start,stream=stream)
            cursor=mov.decode(stream)
            samples=[]
            for pos in range((b-a)*2):
                timestamp=start+15000*pos
                frame=next(f for f in cursor if f.pts>=timestamp)
                assert frame.pts-timestamp<1001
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
