"""Sample the source to locate uninterrupted race scenes without added graphics."""
from series import D,P,Q,read,sha,store,reserve
from PIL import Image, ImageDraw
import av


def scan():
    base=Q/'062'
    folder=D/'game/Lgtt_f8FsSQ'
    source=read(folder/'evidence.json')
    assert 'Creative Commons Attribution' in source['license']
    assert sha(folder/source['name'])==source['sha256']=='6f684771b21fff74537066348cf473539a88bb966a6c000db5004d1b802e12d9'
    assert not source['publicUseConfirmed']
    out=base/('overview-'+sha(P/'overview062.py')[:16])
    out.mkdir(exist_ok=True)
    with av.open(str(folder/source['name'])) as c:
        st,=c.streams
        assert st.type=='video' and st.width==1920 and st.height==1080 and st.average_rate==60
        scale=1/st.time_base
        st.thread_count=2
        times=list(range(5,1254,10))
        pts=[]
        pages={}
        for k in range(0,len(times),36):
            group=times[k:k+36]
            img=Image.new('RGB',(6*228,149*((len(group)+5)//6)),'#142235')
            pen=ImageDraw.Draw(img)
            for j,t in enumerate(group):
                c.seek(int(scale*t),stream=st)
                frame=next(f for f in c.decode(st)if f.pts>=int(scale*t))
                x,y=(j%6)*228,(j//6)*149
                img.paste(frame.to_image().resize((228,128),Image.Resampling.LANCZOS),(x,y))
                pen.text((x+4,y+129),str(t))
                pts.append(frame.pts)
            page=out/f'{k//36:02}.jpg'
            page.parent.mkdir(exist_ok=True)
            img.save(page,quality=95)
            pages[page.name]=sha(page)
        store(out/'times.json',dict(source=source['sha256'],method=sha(P/'overview062.py'),pages=pages,pts=pts,scale=int(scale),selected=False))
    print(out,len(pts),scale)

if __name__=='__main__':
    with reserve('scan-062'):scan()
