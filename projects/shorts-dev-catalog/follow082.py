"""Review silent replay images on their original presentation clock."""
from series import D,P,Q,read,sha,store,reserve
from PIL import Image, ImageDraw
from fractions import Fraction
import av


def cadence(path):
    with av.open(str(path)) as c:
        st,=c.streams
        assert st.type=='video' and (st.width,st.height)==(1920,1080)
        assert st.time_base==Fraction(1,15360) and st.base_rate==60
        pts=sorted(p.pts for p in c.demux(st) if p.pts is not None)
        assert pts==list(range(0,56104*256,256))
        return dict(rate='60/1',step=256,frames=len(pts),scale=15360,last=pts[-1])


def scan(n):
    k = f'{n:03}'
    base = Q/k
    lead = P/f'trials/{k}-lead.json'
    assert sha(lead)=='89b1aa37327299f5981919a63e12c65a984adcce677a21a22c424247b3689781'
    folder = D/'game'/read(lead)['id']
    assert sha(folder/'evidence.json')=='7de9e24e757eae722730aab5741434d339da81082770b4e907f697f2a46b2895'
    source = read(folder/'evidence.json')
    assert 'Creative Commons Attribution' in source['license']
    assert source['id']==read(lead)['id'] and source['author']==read(lead)['author']
    assert sha(folder/source['name'])==source['sha256']
    assert not source['publicUseConfirmed']
    clock=cadence(folder/source['name'])
    out=base/('crossing-'+sha(P/'follow082.py')[:16])
    out.mkdir(exist_ok=True)
    with av.open(str(folder/source['name'])) as c:
        st,=c.streams
        assert st.type=='video' and st.width==1920 and st.height==1080 and st.base_rate==Fraction(clock['rate'])
        scale=1/st.time_base
        st.thread_count=2
        times=[float(t) for t in (*range(276,408,2),*range(535,817,2),*range(817,826))]
        target=out/'times.json'
        if target.exists():
            rec=read(target)
            assert rec['source']==source['sha256'] and rec['method']==sha(P/'follow082.py')
            assert all(sha(out/name)==h for name,h in rec['pages'].items())
            print(out,len(rec['pts']),rec['scale'])
            return
        assert not list(out.glob('*.jpg'))
        pts=[]
        pages={}
        assert st.time_base.numerator==1
        frames=c.decode(st)
        assert len(times)==216
        for k in range(0,len(times),36):
            group=times[k:k+36]
            if k==0:
                c.seek(int(scale*group[0]),stream=st,backward=True)
                frames=c.decode(st)
            img=Image.new('RGB',(6*228,149*((len(group)+5)//6)),'#142235')
            pen=ImageDraw.Draw(img)
            for j,t in enumerate(group):
                if t==535:
                    c.seek(int(scale*t),stream=st,backward=True)
                    frames=c.decode(st)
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
        store(out/'times.json',dict(source=source['sha256'],method=sha(P/'follow082.py'),pages=pages,pts=pts,scale=int(scale),clock=clock,selected=False))
    print(out,len(pts),scale)

if __name__=='__main__':
    import sys
    number=int(sys.argv[1])
    assert number==82
    with reserve(f'follow-{number:03}'):scan(number)
