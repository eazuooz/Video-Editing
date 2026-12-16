"""Find clean intervals. Do not pass isolated glimpses or reaction cutaways into a game shot."""
from series import *
from PIL import Image,ImageDraw
import av
from fractions import Fraction

# Observe casts and visible movement around the float.
def observe():
    root=Q/'099'
    draft=P/'trials/099-scout.json'
    assert sha(draft)=='af2ac4c138c1c8d3f2339c8bfb03ddd38b67eed667ccda80a984876e6ad1284e'
    candidate=read(draft)
    doc=Q/candidate['overview']
    assert sha(doc)==candidate['overviewSha'] and read(doc)['source']==candidate['source']
    assert all(sha(Q/path)==pin for path,pin in candidate['pages'].items())
    assert not any(read(v).get('clip')==candidate['id'] for v in (P/'plans').glob('*.json') if v.stem not in ('099',*candidate['prior']))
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
    with reserve('motion-099'),av.open(str(video))as mov:
        stream,=mov.streams
        assert stream.time_base==Fraction(1,90000) and stream.base_rate==Fraction(30000,1001)
        stamps=read(doc)['original']
        assert stream.start_time==0 and stream.duration==103612509
        assert stream.width==1920 and stream.height==1080
        stream.thread_count=2
        mov.seek(stamps[-1],stream=stream)
        assert list(mov.decode(stream))[-1].pts==stamps[-1]
        dst.mkdir()
        pages={}
        for j,(a,b) in enumerate(WINDOWS):
            sheet=Image.new('RGB',(6*202,134*((6*(b-a)+5)//6)),'#12243a')
            draw=ImageDraw.Draw(sheet)
            offset=(a*90000+3002)//3003
            start=stamps[offset]
            mov.seek(start,stream=stream)
            cursor=mov.decode(stream)
            samples=[]
            for pos in range((b-a)*6):
                timestamp=stamps[(a*90000+pos*15000+3002)//3003]
                frame=next(f for f in cursor if f.pts>=timestamp)
                assert frame.pts==timestamp
                samples.append(frame.pts)
                x,y=pos%6*202,pos//6*134
                sheet.paste(frame.to_image().crop((0,0,1920,1080)).resize((202,114),Image.Resampling.LANCZOS),(x,y))
                draw.text((x+3,y+115),f"{timestamp/90000:.3f}")
            f=dst/f'{j:02}.jpg'
            sheet.save(f,quality=94)
            pages[f.name]=dict(rangeSeconds=[a,b],pts=samples,sha256=sha(f))
        store(dst/'study.json',dict(source=ev['sha256'],draft=sha(draft),survey=candidate['pages'],driver=key,pages=pages,selected=False))
        print(dst,sha(dst/'study.json'),sum(len(p['pts'])for p in pages.values()))
if __name__=='__main__':observe()
