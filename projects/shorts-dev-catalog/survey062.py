"""Game path survey for 062. Keep the source clock at 60 Hz."""
from series import P,Q,D,read,sha,store,reserve
from PIL import Image,ImageDraw
import av

def survey():
    f=P/'trials/062-race-candidates.json'
    assert sha(f)=='6b2a0ac25263db187eb92c2a233ddd22a2641484b6c79457d4d9ae1eff0020a1'
    data=read(f)
    origin=data['source']
    folder=D/'game'/origin['id']
    assert sha(folder/'evidence.json')==data['metadata']
    video=folder/origin['name']
    assert sha(video)==origin['sha256']
    base=Q/'062'/('paths-'+sha(P/'survey062.py')[:16])
    base.mkdir(exist_ok=True)
    with av.open(str(video)) as cap:
        stream=cap.streams.video[0]
        assert not cap.streams.audio and (stream.width,stream.height)==(1920,1080)
        stream.thread_count=2
        assert str(stream.time_base)=='1/15360'
        for a,z in data['windows']:
            for episode,prev in data['exclude'].items():
                prior=P/'plans'/f'{int(episode):03}.json'
                assert sha(prior)==prev['plan'] and prev['ranges']==[[r['start'],r['end']] for r in read(prior)['gameShots'].values()]
                assert all(d<=a or z<=c for c,d in prev['ranges'])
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
                if len(pts)%12==0:
                    pick.append((frame.pts,frame.to_image().resize((256,144),Image.Resampling.LANCZOS)))
                pts.append(frame.pts)
            assert len(pts)==60*(z-a) and pts[0]==a*15360 and all(r-l==256 for l,r in zip(pts,pts[1:]))
            page=Image.new('RGB',(4*256,164*((len(pick)+3)//4)))
            pen=ImageDraw.Draw(page)
            for j,(t,im) in enumerate(pick):
                x,y=j%4*256,j//4*164
                page.paste(im,(x,y))
                pen.text((x+4,y+145),str(t))
            with img.open('xb') as fp:page.save(fp,format='JPEG',quality=95)
            store(stamp,dict(source=sha(f),driver=sha(P/'survey062.py'),timeBase='1/15360',pts=pts,sampled=pts[::12],sheet=sha(img),selected=False))
            print(stamp,len(pts),len(pick))
if __name__=='__main__':
    with reserve('race-062-source-review'):survey()
