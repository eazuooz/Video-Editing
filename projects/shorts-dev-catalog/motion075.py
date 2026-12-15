"""Find clean intervals. Do not pass isolated glimpses or reaction cutaways into a game shot."""
from series import *
from overview075 import cadence
from PIL import Image,ImageDraw
import av
from fractions import Fraction

# Follow the box and the two movers. Skip the title, tutorials, maps, timer transition, and channel overlays.
WINDOWS=[(271,291),(293,309),(338,358),(358,380),(380,400),(400,424),(424,444),
         (444,469),(469,493),(493,515),(545,567),(567,586),(586,609),(609,628),(628,642),(668,685)]
def observe():
    root=Q/'075'
    overview=root/'overview-6e648c7e7adb4dbf/times.json'
    assert sha(overview)=='4a179b79f0b2e92a8338f47ec370831416cddf5e8b6d30a62fc84f627512d1bd'
    report=read(overview)
    draft=P/'trials/075-source-clean.json'
    assert sha(draft)=='068f5bb8890b442169d40890bd6a8b822d7bebf3a10dc6c496cc74af9456133f'
    folder=D/'game'/read(draft)['id']
    ev=read(folder/'evidence.json')
    video=folder/ev['name']
    assert ev['license'].startswith('Creative Commons Attribution') and ev['sha256']==sha(video)==report['source']
    assert cadence(video)==report['clock']
    key=sha(Path(__file__))
    dst=root/('motion-'+key[:16])
    assert not dst.exists()
    with reserve('motion-075'),av.open(str(video))as mov:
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
                assert 0<=frame.pts-timestamp<1001 and frame.pts%1001==0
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
