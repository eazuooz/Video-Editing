"""Find clean intervals. Do not pass isolated glimpses or reaction cutaways into a game shot."""
from series import *
from PIL import Image, ImageDraw
import av
from fractions import Fraction


def stamp(i):
    if type(i) is not int or not 0 <= i < 4773:
        raise ValueError('Invalid source index')
    return i * 256


def cadence(video):
    with av.open(str(video)) as mov:
        st,=mov.streams
        assert st.type=='video' and st.width==1920 and st.height==1080
        assert st.time_base==Fraction(1,15360) and st.base_rate==st.average_rate==60
        pts=sorted(p.pts for p in mov.demux(st) if p.pts is not None)
    assert pts==[stamp(i) for i in range(4773)]
    return dict(rate='60/1',frames=len(pts),scale=15360,last=pts[-1])


def unused(meta):
    old=P/'plans/024.json'
    assert sha(old)==meta['prior']
    cuts=[[round(r['start']*60),round(r['end']*60)] for r in read(old)['gameShots'].values()]
    assert cuts==meta['exclude']
    prior=[p.name for p in (P/'plans').glob('*.json')
           if p.stem.isdigit() and int(p.stem)<85 and meta['id'] in p.read_text('utf8')]
    assert prior==[old.name]
    used=set(j for a,b in cuts for j in range(a,b))
    targets=[j for a,b in meta['ranges'] for j in range(a,b)]
    assert len(targets)==len(set(targets)) and used.isdisjoint(targets)


def observe():
    root=Q/'085'
    draft=P/'trials/085-lead.json'
    assert sha(draft)=='110e213bdd1cebe4164fce480dff98fc0c80f55dc2964d78d6e6a2ebf7d9e957'
    meta=read(draft)
    unused(meta)
    overview=Q/'024/survey-n-K89JlUang-aa2c6a0b2b50.json'
    assert sha(overview)==meta['survey']
    report=read(overview)
    assert sha(overview.with_suffix('.jpg'))==report['sheet']
    folder=D/'game'/meta['id']
    assert sha(folder/'evidence.json')==meta['evidence']
    ev=read(folder/'evidence.json')
    video=folder/ev['name']
    assert ev['license'].startswith('Creative Commons Attribution')
    assert ev['sha256']==sha(video)==report['file']==meta['source']
    clock=cadence(video)
    WINDOWS=[(i,min(i+60,b)) for a,b in meta['ranges'] for i in range(a,b,60)]
    key=sha(Path(__file__))
    dst=root/('motion-'+key[:16])
    assert not dst.exists()
    with reserve('motion-085'),av.open(str(video))as mov:
        stream,=mov.streams
        assert stream.time_base==Fraction(1,15360) and stream.base_rate==60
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
        store(dst/'study.json',dict(source=ev['sha256'],draft=sha(draft),survey=sha(overview),rate=60,clock=clock,driver=key,pages=pages,selected=False))
        print(dst,sha(dst/'study.json'),sum(len(p['pts'])for p in pages.values()))
if __name__=='__main__':observe()
