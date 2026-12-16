"""Find clean intervals. Do not pass isolated glimpses or reaction cutaways into a game shot."""
from series import *
from PIL import Image,ImageDraw
import av
from fractions import Fraction

# Examine the kitchen at a fixed scale, not the source game's undisclosed rendering method.
def observe():
    root=Q/'094'
    draft=P/'trials/094-scout.json'
    assert sha(draft)=='c6eba799440a39cb784d4b7de4df7a5f123da213f0d1b2b5469436b724b095cb'
    candidate=read(draft)
    doc=Q/candidate['overview']
    assert sha(doc)==candidate['overviewSha'] and read(doc)['source']==candidate['source']
    assert all(sha(Q/path)==pin for path,pin in candidate['pages'].items())
    assert not any(read(v).get('clip')==candidate['id'] for v in (P/'plans').glob('*.json') if v.stem not in ('094',*candidate['prior']))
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
    with reserve('motion-094'),av.open(str(video))as mov:
        stream,=mov.streams
        assert stream.time_base==Fraction(1,15360) and stream.average_rate==30
        # This fragmented file has no frame count. Verify duration, clock and observed endpoints.
        assert stream.start_time==0 and stream.duration==1214*512 and stream.frames in (0,1214)
        assert stream.base_rate==stream.average_rate and stream.width==1920 and stream.height==1080
        stream.thread_count=2
        mov.seek(stream.duration-512,stream=stream)
        assert list(mov.decode(stream))[-1].pts==stream.duration-512
        dst.mkdir()
        pages={}
        for j,(a,b) in enumerate(WINDOWS):
            sheet=Image.new('RGB',(6*202,134*((6*(b-a)+5)//6)),'#12243a')
            draw=ImageDraw.Draw(sheet)
            start=a*15360
            mov.seek(start,stream=stream)
            cursor=mov.decode(stream)
            samples=[]
            for pos in range((b-a)*6):
                timestamp=start+2560*pos
                frame=next(f for f in cursor if f.pts>=timestamp)
                assert 0<=frame.pts-timestamp<512 and frame.pts%512==0
                samples.append(frame.pts)
                x,y=pos%6*202,pos//6*134
                sheet.paste(frame.to_image().crop((165,240,1017,720)).resize((202,114),Image.Resampling.LANCZOS),(x,y))
                draw.text((x+3,y+115),f"{a+pos/6:.3f}")
            f=dst/f'{j:02}.jpg'
            sheet.save(f,quality=94)
            pages[f.name]=dict(rangeSeconds=[a,b],pts=samples,sha256=sha(f))
        store(dst/'study.json',dict(source=ev['sha256'],draft=sha(draft),survey=candidate['pages'],driver=key,pages=pages,selected=False))
        print(dst,sha(dst/'study.json'),sum(len(p['pts'])for p in pages.values()))
if __name__=='__main__':observe()
