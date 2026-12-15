"""Sample the source to locate environmental effects or ladder contact without added graphics."""
from series import D,P,Q,read,sha,store,reserve
from PIL import Image, ImageDraw
from fractions import Fraction
import av


def cadence(path):
    # 60 fps in a millisecond time base alternates 17 and 16 ticks per frame.
    # Verify every packet on the presentation clock, including the last one.
    with av.open(str(path)) as c:
        st,=c.streams
        assert st.type=='video' and (st.width,st.height)==(1920,1080)
        assert st.base_rate==60 and st.time_base.numerator==1
        pts=sorted(p.pts for p in c.demux(st) if p.pts is not None)
        scale=st.time_base.denominator
        assert pts and pts[0]==0 and len(pts)==len(set(pts))
        error=max(abs(t*60-i*scale) for i,t in enumerate(pts))
        assert error<=30, (scale,error)
        return dict(rate=60,demuxAverage=str(st.average_rate),frames=len(pts),scale=scale,
                    maxErrorTicks=str(Fraction(error,60)),last=pts[-1])


def scan(n):
    k = f'{n:03}'
    base = Q/k
    lead = P/f'trials/{k}-source-candidate.json'
    assert sha(lead) == {
        64: '84d6311ad1325b7191c5891f8ee1bcb2193ceb63be860c4f660b14aa2c76ac37',
        65: '9da512c055dcf31a3ab1b14ecb4cb00ec115699cfbc992b02ef009156173a280',
    }[n]
    folder = D/'game'/read(lead)['id']
    source = read(folder/'evidence.json')
    assert 'Creative Commons Attribution' in source['license']
    assert source['id']==read(lead)['id'] and source['author']==read(lead)['author']
    assert sha(folder/source['name'])==source['sha256']
    assert not source['publicUseConfirmed']
    clock=cadence(folder/source['name'])
    out=base/('overview-'+sha(P/'overview064.py')[:16])
    out.mkdir(exist_ok=True)
    with av.open(str(folder/source['name'])) as c:
        st,=c.streams
        assert st.type=='video' and st.width==1920 and st.height==1080 and st.base_rate==clock['rate']
        scale=1/st.time_base
        st.thread_count=2
        times=[float(t) for t in range(0,int(float(source['probe']['format']['duration'])),2 if n==64 else 1)]
        target=out/'times.json'
        if target.exists():
            rec=read(target)
            assert rec['source']==source['sha256'] and rec['method']==sha(P/'overview064.py')
            assert all(sha(out/name)==h for name,h in rec['pages'].items())
            print(out,len(rec['pts']),rec['scale'])
            return
        assert not list(out.glob('*.jpg'))
        pts=[]
        pages={}
        assert st.time_base.numerator==1
        frames=c.decode(st)
        for k in range(0,len(times),36):
            group=times[k:k+36]
            img=Image.new('RGB',(6*228,149*((len(group)+5)//6)),'#142235')
            pen=ImageDraw.Draw(img)
            for j,t in enumerate(group):
                frame=next(f for f in frames if f.pts>=int(scale*t))
                assert frame.pts==int(scale*t)
                x,y=(j%6)*228,(j//6)*149
                img.paste(frame.to_image().resize((228,128),Image.Resampling.LANCZOS),(x,y))
                pen.text((x+4,y+129),str(t))
                pts.append(frame.pts)
            page=out/f'{k//36:02}.jpg'
            page.parent.mkdir(exist_ok=True)
            img.save(page,quality=95)
            pages[page.name]=sha(page)
        store(out/'times.json',dict(source=source['sha256'],method=sha(P/'overview064.py'),pages=pages,pts=pts,scale=int(scale),clock=clock,selected=False))
    print(out,len(pts),scale)

if __name__=='__main__':
    import sys
    number=int(sys.argv[1])
    assert number in (64,65)
    with reserve(f'scan-{number:03}'):scan(number)
