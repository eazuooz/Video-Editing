"""Disposable inspection frames for 047. Keep the original 1/15360 time base."""
from series import P,Q,D,read,sha,store,reserve
from PIL import Image,ImageDraw
import av

def survey():
    f=P/'trials/047-route-candidates.json'
    assert sha(f)=='30a4b6aaac873a52cdbc840c79664cb4b722739b7f6d3413547f760b70527caf'
    data=read(f)
    origin=data['candidate']
    folder=D/'game'/origin['id']
    evidence=folder/'evidence.json'
    assert sha(evidence)=='d63160be19fb341c0d2892349bbcf6b7060eee6be46c960b7e58c4b4aabbec55'
    assert read(evidence)==origin
    assert data['reference']==sha(P/'trials/047-reference-listening.json')
    prior=P/'plans/031.json'
    assert sha(prior)=='bf65ffadb58cc66f4aad24960a8691e35698d5e4f66a73fccf1ccbc655f4aeeb'
    assert [p for p in (P/'plans').glob('*.json') if int(p.stem)<47 and read(p)['clip']==origin['id']]==[prior]
    assert [[r['start'], r['end']] for r in read(prior)['gameShots'].values()]==data['exclude031']
    assert all(t<=a or b<=s for s,t in data['investigate'] for a,b in data['exclude031'])
    video=folder/origin['name']
    assert sha(video)==origin['sha256']
    base=Q/'047'/('routes-'+sha(P/'survey047.py')[:16])
    base.mkdir(exist_ok=True)
    with av.open(str(video)) as cap:
        stream=cap.streams.video[0]
        stream.thread_count=2
        assert not cap.streams.audio and (stream.width,stream.height,str(stream.time_base))==(1920,1080,'1/15360')
        for a,z in data['investigate']:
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
            store(stamp,dict(source=sha(f),driver=sha(P/'survey047.py'),timeBase='1/15360',pts=pts,sampled=pts[::60],sheet=sha(img),selected=False))
            print(stamp,len(pts),len(pick))
if __name__=='__main__':
    with reserve('route-047-source-review'):survey()
