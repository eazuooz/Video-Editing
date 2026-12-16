"""Review silent replay images on their original presentation clock."""
from series import D,P,Q,read,sha,store,reserve
from PIL import Image, ImageDraw
from fractions import Fraction
import av


def cadence(path):
    with av.open(str(path)) as c:
        st,=c.streams
        assert st.type=='video' and (st.width,st.height)==(1920,1080)
        import timing084 as clock
        assert st.time_base==Fraction(1,clock.SCALE) and st.base_rate==60
        pts=sorted(p.pts for p in c.demux(st) if p.pts is not None)
        assert pts==[clock.stamp(i) for i in range(clock.TOTAL)]
        return dict(rate='60/1',frames=len(pts),scale=clock.SCALE,last=pts[-1],cadence=sha(P/'timing084.py'))


def scan(n):
    k = f'{n:03}'
    base = Q/k
    lead = P/f'trials/{k}-lead.json'
    assert sha(lead)=='8fd2e0007201d1f05afb4f9b0e5d53865daaa7bcf9f334489af6dd1f273e9b15'
    folder = D/'game'/read(lead)['id']
    assert sha(folder/'evidence.json')=='ad4dac128d74331442d31e9faba388895cf9186f52129012fcfe229f4dcf1bf5'
    source = read(folder/'evidence.json')
    assert 'Creative Commons Attribution' in source['license']
    assert source['id']==read(lead)['id'] and source['author']==read(lead)['author']
    assert sha(folder/source['name'])==source['sha256']
    assert not source['publicUseConfirmed']
    clock=cadence(folder/source['name'])
    out=base/('overview-'+sha(P/'scan084.py')[:16])
    out.mkdir(exist_ok=True)
    with av.open(str(folder/source['name'])) as c:
        st,=c.streams
        assert st.type=='video' and st.width==1920 and st.height==1080 and st.base_rate==Fraction(clock['rate'])
        scale=1/st.time_base
        st.thread_count=2
        # Whole-source survey plus a closer pass over the gameplay chapter.
        indices = set(range(0,clock['frames'],240)) | set(range(177*60,288*60,30))
        times=[Fraction(t,60) for t in sorted(indices)]
        target=out/'times.json'
        if target.exists():
            rec=read(target)
            assert rec['source']==source['sha256'] and rec['method']==sha(P/'scan084.py')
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
            if k==0:
                c.seek(int(scale*group[0]),stream=st,backward=True)
                frames=c.decode(st)
            img=Image.new('RGB',(6*228,149*((len(group)+5)//6)),'#142235')
            pen=ImageDraw.Draw(img)
            for j,t in enumerate(group):
                frame=next(f for f in frames if f.pts>=int(scale*t))
                assert frame.pts==int(scale*t)
                x,y=(j%6)*228,(j//6)*149
                img.paste(frame.to_image().resize((228,128),Image.Resampling.LANCZOS),(x,y))
                pen.text((x+4,y+129),format(float(t),'.2f'))
                pts.append(frame.pts)
            page=out/f'{k//36:02}.jpg'
            page.parent.mkdir(exist_ok=True)
            img.save(page,quality=95)
            pages[page.name]=sha(page)
        store(out/'times.json',dict(source=source['sha256'],method=sha(P/'scan084.py'),pages=pages,pts=pts,scale=int(scale),clock=clock,selected=False))
    print(out,len(pts),scale)

if __name__=='__main__':
    import sys
    number=int(sys.argv[1])
    assert number==84
    with reserve(f'scan-{number:03}'):scan(number)
