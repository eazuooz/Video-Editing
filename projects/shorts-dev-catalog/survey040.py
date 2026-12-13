"""Disposable inspection frames for 040. Keep the source clock in milliseconds."""
from series import P,Q,D,read,sha,store,reserve
from PIL import Image,ImageDraw
import av

def survey():
    f=P/'trials/040-jump-study.json'
    assert sha(f)=='e8acbce1f0511988b62159b470a09ee0229dd5f0e6f9ed1f4f97c96f350d428c'
    data=read(f)
    origin=data['source']
    folder=D/'game'/origin['id']
    assert sha(folder/'evidence.json')==data['metadata']
    video=folder/origin['name']
    assert sha(video)==origin['sha256']
    base=Q/'040'/('paths-'+sha(P/'survey040.py')[:16])
    base.mkdir(exist_ok=True)
    with av.open(str(video)) as cap:
        stream=cap.streams.video[0]
        stream.thread_count=2
        assert str(stream.time_base)=='1/1000'
        for a,z in data['searchSeconds']:
            stamp=base/f'{a:03}.json'
            img=stamp.with_suffix('.jpg')
            if stamp.exists():
                previous=read(stamp)
                assert previous['source']==sha(f) and previous['sheet']==sha(img)
                continue
            cap.seek(a*1000,stream=stream,backward=True)
            pick=[];pts=[]
            for frame in cap.decode(stream):
                if frame.pts<a*1000:continue
                if frame.pts>=z*1000:break
                if len(pts)%12==0:
                    pick.append((frame.pts,frame.to_image().resize((256,144),Image.Resampling.LANCZOS)))
                pts.append(frame.pts)
            assert len(pts)>50*(z-a) and all(l<r for l,r in zip(pts,pts[1:]))
            page=Image.new('RGB',(4*256,164*((len(pick)+3)//4)))
            pen=ImageDraw.Draw(page)
            for j,(t,im) in enumerate(pick):
                x,y=j%4*256,j//4*164
                page.paste(im,(x,y))
                pen.text((x+4,y+145),str(t))
            with img.open('xb') as fp:page.save(fp,format='JPEG',quality=95)
            store(stamp,dict(source=sha(f),driver=sha(P/'survey040.py'),timeBase='1/1000',pts=pts,sampled=pts[::12],sheet=sha(img),selected=False))
            print(stamp,len(pts),len(pick))
if __name__=='__main__':
    with reserve('jump-040-source-review'):survey()
