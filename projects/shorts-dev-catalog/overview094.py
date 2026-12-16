"""Sample the source to locate interactions with kitchen furniture without added graphics."""
from series import D,P,Q,read,sha,store,reserve
from PIL import Image, ImageDraw
import av


def scan():
    base=Q/'094'
    folder=D/'game/waRf3Xnc0Ys'
    source=read(folder/'evidence.json')
    assert 'Creative Commons Attribution' in source['license']
    assert sha(folder/source['name'])==source['sha256']=='4e12773858f2b9a4f0ffec6b5bee063e9da4aa2c06139c34708dc1b7cb1e757e'
    assert not source['publicUseConfirmed']
    out=base/('overview-'+sha(P/'overview094.py')[:16])
    assert not out.exists()
    out.mkdir()
    with av.open(str(folder/source['name'])) as c:
        st,=c.streams
        assert st.type=='video' and st.width==1920 and st.height==1080 and st.average_rate==30 and st.duration==621568
        scale=1/st.time_base
        st.thread_count=2
        times=[k/3 for k in range(122)]
        pts=[]
        pages={}
        assert st.time_base.denominator==15360
        frames=c.decode(st)
        for k in range(0,len(times),36):
            group=times[k:k+36]
            img=Image.new('RGB',(6*228,149*((len(group)+5)//6)),'#142235')
            pen=ImageDraw.Draw(img)
            for j,t in enumerate(group):
                frame=next(f for f in frames if f.pts>=int(scale*t))
                x,y=(j%6)*228,(j//6)*149
                img.paste(frame.to_image().resize((228,128),Image.Resampling.LANCZOS),(x,y))
                pen.text((x+4,y+129),f'{t:.3f} s')
                pts.append(frame.pts)
            page=out/f'{k//36:02}.jpg'
            page.parent.mkdir(exist_ok=True)
            img.save(page,quality=95)
            pages[page.name]=sha(page)
        assert pts==[5120*k for k in range(122)]
        store(out/'times.json',dict(source=source['sha256'],method=sha(P/'overview094.py'),pages=pages,pts=pts,scale=int(scale),selected=False))
    print(out,len(pts),scale)

if __name__=='__main__':
    with reserve('scan-094'):scan()
