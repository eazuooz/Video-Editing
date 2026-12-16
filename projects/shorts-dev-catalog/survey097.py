"""Sample the source to locate worker groups in relation to the village without added graphics."""
from series import D,P,Q,read,sha,store,reserve
from PIL import Image, ImageDraw
import av


def scan():
    base=Q/'097'
    folder=D/'game/I_ncdBAyTOE'
    source=read(folder/'evidence.json')
    assert 'Creative Commons Attribution' in source['license']
    assert sha(folder/source['name'])==source['sha256']=='938346f2470c059502d06a4f649b07e1cc43fbe090040ca03c0449d093de04fb'
    assert not source['publicUseConfirmed']
    out=base/('overview-'+sha(P/'survey097.py')[:16])
    assert not out.exists()
    out.mkdir()
    with av.open(str(folder/source['name'])) as c:
        st,=c.streams
        assert st.type=='video' and st.width==1920 and st.height==1080 and st.base_rate==st.average_rate and st.base_rate==30 and st.duration==20380672
        scale=1/st.time_base
        st.thread_count=2
        times=[k for k in range(216)]
        pts=[]
        pages={}
        assert scale==15360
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
        for f in seq:
            if f.pts>=216*scale:break
        print(len(all_pts), all_pts[-4:])
        assert len(pts)==216 and all(0<=p-int(scale*t)<512 for p,t in zip(pts,times,strict=True))
        assert all_pts==[512*i for i in range(6481)]
        store(out/'times.json',dict(source=source['sha256'],method=sha(P/'survey097.py'),pages=pages,pts=pts,prefixPts=all_pts,scale=int(scale),selected=False))
    print(out,len(pts),scale)

if __name__=='__main__':
    with reserve('scan-097'):scan()
