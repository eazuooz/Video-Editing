"""Sample the source to locate visible casts, bobber travel, bites and retrieved items without added graphics."""
from series import D,P,Q,read,sha,store,reserve
from PIL import Image, ImageDraw
import av


def scan():
    base=Q/'099'
    folder=D/'game/_S_tG_8bMTA'
    source=read(folder/'evidence.json')
    assert 'Creative Commons Attribution' in source['license']
    assert sha(folder/source['name'])==source['sha256']=='532f75e3ecf1bb6f2500e4b33c3ff49b39921f18f672e3d7a85de52c0af5e00b'
    assert not source['publicUseConfirmed']
    out=base/('overview-'+sha(P/'town099.py')[:16])
    assert not out.exists()
    out.mkdir()
    with av.open(str(folder/source['name'])) as c:
        st,=c.streams
        assert st.type=='video' and st.width==1920 and st.height==1080 and st.base_rate==st.average_rate and st.base_rate*1001==30000 and st.duration==103612509
        scale=1/st.time_base
        st.thread_count=2
        times=[k*3 for k in range(384)]
        pts=[]
        pages={}
        assert scale==90000
        frames=c.decode(st)
        def consume():
            for frame in frames:
                all_pts.append(frame.pts)
                yield frame
        all_pts=[]
        seq=consume()
        for k in range(0,len(times),36):
            group=times[k:k+36]
            img=Image.new('RGB',(6*228,149*((len(group)+5)//6)),'#142235')
            pen=ImageDraw.Draw(img)
            for j,t in enumerate(group):
                frame=next(f for f in seq if f.pts>=int(scale*t))
                x,y=(j%6)*228,(j//6)*149
                img.paste(frame.to_image().resize((228,128),Image.Resampling.LANCZOS),(x,y))
                pen.text((x+4,y+129),f'{t:.3f} s')
                pts.append(frame.pts)
            page=out/f'{k//36:02}.jpg'
            page.parent.mkdir(exist_ok=True)
            img.save(page,quality=95)
            pages[page.name]=sha(page)
        for f in seq:pass
        print(len(all_pts), all_pts[-4:])
        assert len(pts)==384 and all(0<=p-int(scale*t)<3003 for p,t in zip(pts,times,strict=True))
        assert all_pts==[3003*i for i in range(34503)]
        store(out/'times.json',dict(source=source['sha256'],method=sha(P/'town099.py'),pages=pages,pts=pts,original=all_pts,scale=int(scale),selected=False))
    print(out,len(pts),scale)

if __name__=='__main__':
    with reserve('scan-099'):scan()
