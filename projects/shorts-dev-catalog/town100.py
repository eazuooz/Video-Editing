"""Index the whole developer video and sample the road, wheels, suspension and framing once per second."""
from series import D,P,Q,read,sha,store,reserve
from PIL import Image, ImageDraw
import av


def scan():
    base=Q/'100'
    folder=D/'game/FPX2qRQAnBo'
    source=read(folder/'evidence.json')
    assert sha(folder/'evidence.json')=='6f3d93eb179d11da5e92d283cd33c622e33702ed1ec2c18709a97ce988b11e5e'
    assert source['author']=='BeamNG' and source['url']==read(P/'trials/100-lead.json')['url']
    assert sha(folder/source['name'])==source['sha256']=='47c031dfb6faffb6d6b68c472aa378f1cd79d60bc23a869ba07a759fbb3634cf'
    assert not source['publicUseConfirmed']
    out=base/('overview-'+sha(P/'town100.py')[:16])
    assert not out.exists()
    out.mkdir()
    with av.open(str(folder/source['name'])) as c:
        st,=c.streams
        assert st.type=='video' and st.width==1920 and st.height==1080 and st.base_rate==30 and st.start_time==0
        scale=1/st.time_base
        st.thread_count=2
        times=list(range(285))
        pts=[]
        pages={}
        assert scale==1000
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
        assert len(pts)==285 and all(0<=p-int(scale*t)<50 for p,t in zip(pts,times,strict=True))
        assert all_pts[0]==0 and all_pts[-1] >= 284000 and all(a<b for a,b in zip(all_pts,all_pts[1:]))
        print('Intervals in milliseconds',sorted(set(b-a for a,b in zip(all_pts,all_pts[1:])))[:16])
        store(out/'times.json',dict(source=source['sha256'],method=sha(P/'town100.py'),pages=pages,pts=pts,original=all_pts,scale=int(scale),selected=False))
    print(out,len(pts),scale)

if __name__=='__main__':
    with reserve('scan-100'):scan()
