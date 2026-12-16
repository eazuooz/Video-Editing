"""Find clean intervals. Do not pass isolated glimpses or reaction cutaways into a game shot."""
from series import *
from PIL import Image,ImageDraw
import av
from fractions import Fraction

# Track changing visibility, not the source game's undisclosed rendering method.
def observe():
    root=Q/'092'
    draft=P/'trials/092-scout.json'
    assert sha(draft)=='30269d11bfe2b25adbd8eb727855627bd8a28b73fb0b473d423ca19d08f1c705'
    candidate=read(draft)
    doc=Q/candidate['overview']
    assert sha(doc)==candidate['overviewSha'] and read(doc)['file']==candidate['source']
    assert all(sha(Q/path)==pin for path,pin in candidate['pages'].items())
    assert not any(read(v).get('clip')==candidate['id'] for v in (P/'plans').glob('*.json') if v.stem not in ('092',*candidate['prior']))
    for k,pin in candidate['prior'].items():
        assert sha(P/'plans'/(k+'.json'))==pin
    WINDOWS=candidate['observe']
    assert all(z<=i or a>=j for a,z in WINDOWS for i,j in candidate['oldWindows'].values())
    folder=D/'game'/read(draft)['id']
    ev=read(folder/'evidence.json')
    video=folder/ev['name']
    assert ev['license'].startswith('Creative Commons Attribution') and ev['sha256']==sha(video)==candidate['source']
    assert sha(folder/'evidence.json')==candidate['evidence']
    key=sha(Path(__file__))
    dst=root/('motion-'+key[:16])
    assert not dst.exists()
    with reserve('motion-092'),av.open(str(video))as mov:
        stream,=mov.streams
        assert stream.time_base==Fraction(1,60000) and stream.average_rate==Fraction(60000,1001)
        # This fragmented file has no frame count. Verify duration, clock and observed endpoints.
        assert stream.start_time==0 and stream.duration==56510*1001 and stream.frames in (0,56510)
        assert stream.base_rate==stream.average_rate and stream.width==1920 and stream.height==1080
        stream.thread_count=2
        mov.seek(stream.duration-1001,stream=stream)
        assert list(mov.decode(stream))[-1].pts==stream.duration-1001
        dst.mkdir()
        pages={}
        for j,(a,b) in enumerate(WINDOWS):
            sheet=Image.new('RGB',(6*202,134*((6*(b-a)+5)//6)),'#12243a')
            draw=ImageDraw.Draw(sheet)
            start=a*60000
            mov.seek(start,stream=stream)
            cursor=mov.decode(stream)
            samples=[]
            for pos in range((b-a)*6):
                timestamp=start+10000*pos
                frame=next(f for f in cursor if f.pts>=timestamp)
                assert 0<=frame.pts-timestamp<1001 and frame.pts%1001==0
                samples.append(frame.pts)
                x,y=pos%6*202,pos//6*134
                sheet.paste(frame.to_image().resize((202,114),Image.Resampling.LANCZOS),(x,y))
                draw.text((x+3,y+115),f"{a+pos/6:.3f}")
            f=dst/f'{j:02}.jpg'
            sheet.save(f,quality=94)
            pages[f.name]=dict(rangeSeconds=[a,b],pts=samples,sha256=sha(f))
        store(dst/'study.json',dict(source=ev['sha256'],draft=sha(draft),survey=candidate['pages'],driver=key,pages=pages,selected=False))
        print(dst,sha(dst/'study.json'),sum(len(p['pts'])for p in pages.values()))
if __name__=='__main__':observe()
