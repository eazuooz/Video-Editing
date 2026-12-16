"""Find clean intervals. Do not pass isolated glimpses or reaction cutaways into a game shot."""
from series import *
from scan082 import cadence
from PIL import Image,ImageDraw
import av
from fractions import Fraction

# Six samples per second. Source index is on the 60 Hz stream clock.
WINDOWS=[(207,214),(214,220),(278,286),(296,302),(302,308),(392,400),(454,462),(470,478),(534,540)]
def observe():
    root=Q/'082'
    overview=root/'overview-8381f0b5abbf80fc/times.json'
    crossing=root/'crossing-93364ac65c35fafb/times.json'
    assert sha(overview)=='47d6e3af07aebcee25691fc04be82fcdcd23a2df0692478470c1cc9f0378c444'
    assert sha(crossing)=='cda8dd71ba7596c1066ab51e783bc21396676740b9134122f4e160ed672095f6'
    report=read(overview)
    assert report['source']==read(crossing)['source']
    for f in [overview,crossing]:
        assert all(sha(f.parent/k)==v for k,v in read(f)['pages'].items())
    draft=P/'trials/082-lead.json'
    assert sha(draft)=='89b1aa37327299f5981919a63e12c65a984adcce677a21a22c424247b3689781'
    folder=D/'game'/read(draft)['id']
    ev=read(folder/'evidence.json')
    video=folder/ev['name']
    assert ev['license'].startswith('Creative Commons Attribution') and ev['sha256']==sha(video)==report['source']
    assert cadence(video)==report['clock']
    key=sha(Path(__file__))
    dst=root/('motion-'+key[:16])
    assert not dst.exists()
    with reserve('motion-082'),av.open(str(video))as mov:
        stream,=mov.streams
        assert stream.time_base==Fraction(1,15360) and stream.base_rate==60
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
                draw.text((x+3,y+115),str(frame.pts//256))
            f=dst/f'{j:02}.jpg'
            sheet.save(f,quality=94)
            pages[f.name]=dict(rangeSeconds=[a,b],pts=samples,sha256=sha(f))
        store(dst/'study.json',dict(source=ev['sha256'],draft=sha(draft),survey=sha(overview),crossing=sha(crossing),driver=key,pages=pages,selected=False))
        print(dst,sha(dst/'study.json'),sum(len(p['pts'])for p in pages.values()))
if __name__=='__main__':observe()
