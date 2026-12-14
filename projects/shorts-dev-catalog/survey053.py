"""Disposable inspection frames for 053. Keep the original 1/15360 time base."""
from series import P,Q,D,read,sha,store,reserve
from PIL import Image,ImageDraw
import av

def survey():
    f=P/'trials/053-card-candidates.json'
    assert sha(f)=='f6557aba3bfc57cd92e2436ae4198d24ae337a1fa0c5eb5da042db0e9dae8921'
    data=read(f)
    origin=data['source']
    folder=D/'game'/origin['id']
    assert sha(folder/'evidence.json')==data['metadata']
    assert data['reference']==sha(P/'trials/053-reference-listening.json')
    assert set(data['exclude'])=={'26','46'}
    for key,prior in data['exclude'].items():
        plan=P/f'plans/{int(key):03}.json'
        assert sha(plan)==prior['plan']
        assert prior['ranges']==[[t['start'],t['end']]for t in read(plan)['gameShots'].values()]
        assert all(t<=a or b<=s for s,t in data['windows'] for a,b in prior['ranges'])
    video=folder/origin['name']
    assert sha(video)==origin['sha256']
    base=Q/'053'/('cards-'+sha(P/'survey053.py')[:16])
    base.mkdir(exist_ok=True)
    with av.open(str(video)) as cap:
        stream=cap.streams.video[0]
        assert not cap.streams.audio and (stream.width,stream.height)==(1920,1080) and stream.average_rate==60
        stream.thread_count=2
        assert str(stream.time_base)=='1/15360'
        for a,z in data['windows']:
            stamp=base/f'{a:03}.json'
            img=stamp.with_suffix('.jpg')
            if stamp.exists():
                previous=read(stamp)
                assert previous['source']==sha(f) and previous['sheet']==sha(img)
                continue
            cap.seek(a*15360,stream=stream,backward=True)
            pick=[];pts=[]
            for frame in cap.decode(stream):
                if frame.pts<a*15360:continue
                if frame.pts>=z*15360:break
                if len(pts)%60==0:
                    pick.append((frame.pts,frame.to_image().resize((256,144),Image.Resampling.LANCZOS)))
                pts.append(frame.pts)
            assert len(pts)==60*(z-a) and all(r-l==256 for l,r in zip(pts,pts[1:]))
            page=Image.new('RGB',(4*256,164*((len(pick)+3)//4)))
            pen=ImageDraw.Draw(page)
            for j,(t,im) in enumerate(pick):
                x,y=j%4*256,j//4*164
                page.paste(im,(x,y))
                pen.text((x+4,y+145),f"{t/15360:.3f}s   {t}")
            with img.open('xb') as fp:page.save(fp,format='JPEG',quality=95)
            store(stamp,dict(source=sha(f),driver=sha(P/'survey053.py'),timeBase='1/15360',pts=pts,sampled=pts[::60],sheet=sha(img),selected=False))
            print(stamp,len(pts),len(pick))
if __name__=='__main__':
    with reserve('card-053-source-review'):survey()
