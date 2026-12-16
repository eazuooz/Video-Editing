"""Sample the source to locate the train in relation to fixed scenery without added graphics."""
from series import D,P,Q,read,sha,store,reserve
from PIL import Image, ImageDraw
import av


def scan():
    base=Q/'096'
    folder=D/'game/MKi0sz3Nso4'
    source=read(folder/'evidence.json')
    assert 'Creative Commons Attribution' in source['license']
    assert sha(folder/source['name'])==source['sha256']=='c3fd5099da27009bb53a6b3a544db30913ab329094e37188fbd327abd8fd80ea'
    assert not source['publicUseConfirmed']
    out=base/('overview-'+sha(P/'overview096.py')[:16])
    assert not out.exists()
    out.mkdir()
    with av.open(str(folder/source['name'])) as c:
        st,=c.streams
        assert st.type=='video' and st.width==1920 and st.height==1080 and st.base_rate==st.average_rate and st.base_rate*1001==30000 and st.duration==5896891
        scale=1/st.time_base
        st.thread_count=2
        times=[k*1.5 for k in range(131)]
        pts=[]
        pages={}
        assert scale==30000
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
        assert len(pts)==131 and all(0<=p-int(scale*t)<1001 for p,t in zip(pts,times,strict=True))
        assert all_pts==[1001*i for i in range(5891)]
        store(out/'times.json',dict(source=source['sha256'],method=sha(P/'overview096.py'),pages=pages,pts=pts,original=all_pts,scale=int(scale),selected=False))
    print(out,len(pts),scale)

if __name__=='__main__':
    with reserve('scan-096'):scan()
