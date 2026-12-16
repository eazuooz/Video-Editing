"""Find clean intervals. Do not pass isolated glimpses or reaction cutaways into a game shot."""
from series import *
from overview080 import cadence
from PIL import Image,ImageDraw
import av
from fractions import Fraction

# Inspect slide entry, turns, the upward arc and splash at quarter-second intervals.
WINDOWS=[(9,24),(32,48),(49,65),(65,81),(81,97),(97,110)]
def observe():
    root=Q/'080'
    overview=root/'overview-d1d344cbf71ab725/times.json'
    assert sha(overview)=='7fa1b0cf0dc7bfeed390dc05c2a94fb9190201e661c2a9f370203e9d20a7be6c'
    report=read(overview)
    draft=P/'trials/080-source-clean.json'
    assert sha(draft)=='5f000de4544ce4340dcad60286a2f79dc5d704c77b6dcaeae31c72ce380bf10c'
    folder=D/'game'/read(draft)['id']
    ev=read(folder/'evidence.json')
    video=folder/ev['name']
    assert ev['license'].startswith('Creative Commons Attribution') and ev['sha256']==sha(video)==report['source']
    assert cadence(video)==report['clock']
    key=sha(Path(__file__))
    dst=root/('motion-'+key[:16])
    assert not dst.exists()
    with reserve('motion-080'),av.open(str(video))as mov:
        stream,=mov.streams
        assert stream.time_base==Fraction(1,1000) and stream.base_rate==Fraction(60000,1001)
        stream.thread_count=2
        dst.mkdir()
        pages={}
        for j,(a,b) in enumerate(WINDOWS):
            sheet=Image.new('RGB',(6*202,134*(((b-a)*4+5)//6)),'#12243a')
            draw=ImageDraw.Draw(sheet)
            start=a*1000
            mov.seek(start,stream=stream)
            cursor=mov.decode(stream)
            samples=[]
            for pos in range((b-a)*4):
                timestamp=start+250*pos
                frame=next(f for f in cursor if f.pts>=timestamp)
                assert timestamp<=frame.pts<=timestamp+17
                samples.append(frame.pts)
                x,y=pos%6*202,pos//6*134
                sheet.paste(frame.to_image().resize((202,114),Image.Resampling.LANCZOS),(x,y))
                draw.text((x+3,y+115),str(frame.pts/1000))
            f=dst/f'{j:02}.jpg'
            sheet.save(f,quality=94)
            pages[f.name]=dict(rangeSeconds=[a,b],pts=samples,sha256=sha(f))
        store(dst/'study.json',dict(source=ev['sha256'],draft=sha(draft),survey=sha(overview),driver=key,pages=pages,selected=False))
        print(dst,sha(dst/'study.json'),sum(len(p['pts'])for p in pages.values()))
if __name__=='__main__':observe()
