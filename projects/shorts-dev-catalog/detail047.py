"""Study motion against fixed landmarks. The green sector isn't a route."""
from series import D, P, Q, read, reserve, sha, store
from PIL import Image, ImageDraw
from pathlib import Path
import av

# Origin and width of a 16:9 detail inside the original 1920 x 1080 frame.
windows = {60: (670, 384, 1088), 133: (208, 80, 1408),
           310: (502, 87, 992), 396: (392, 252, 1120)}


def inspect():
    survey=P/'trials/047-route-survey.json'
    assert sha(survey)=='1fde243f6d0f2a949fe2e596b372e635302678c3077dcb3e8c2412c2e9c1a545'
    data=read(survey)
    previous=P/'trials/047-route-candidates.json'
    assert sha(previous)==data['candidates']
    game=data['source']
    original=D/'game'/game['id']/game['name']
    assert sha(original)==game['sha256']
    method=sha(Path(__file__))
    base=Q/'047'
    out=base/('detail-'+method[:16])
    out.mkdir(exist_ok=True)
    with av.open(str(original)) as movie:
        video=movie.streams.video[0]
        assert (video.width,video.height,str(video.time_base))==(1920,1080,'1/15360')
        video.thread_count=2
        for entry in data['observed']:
            a,z=entry['consider']
            assert all(z<=b or a>=e for b,e in read(previous)['exclude031'])
            record=base/entry['report']
            assert sha(record)==entry['sha256']
            times=[v for v in read(record)['pts'] if a*15360<=v<z*15360]
            assert times==list(range(a*15360,z*15360,256))
            x,y,width=windows[a]
            box=(x,y,x+width,y+width*9//16)
            assert x>=0 and y>=0 and box[2]<=1920 and box[3]<=1080
            sheet=out/f'{a:03}.jpg'
            proof=sheet.with_suffix('.json')
            if proof.exists():
                result=read(proof)
                assert result['sheet']==sha(sheet) and result['driver']==method
                assert result['source']==game['sha256'] and result['survey']==sha(survey)
                continue
            samples=times[::30]
            assert len(samples)==16
            page=Image.new('RGB',(1280,800))
            draw=ImageDraw.Draw(page)
            pts=[]
            movie.seek(times[0],stream=video,backward=True)
            for frame in movie.decode(video):
                t=frame.pts
                if t<times[0]:
                    continue
                if t>times[-1]:
                    break
                pts.append(t)
                if t in samples:
                    i=samples.index(t)
                    left,top=i%4*320,i//4*200
                    view=frame.to_image().crop(box).resize((320,180),Image.Resampling.LANCZOS)
                    page.paste(view,(left,top))
                    draw.text((left+4,top+181),f'{t/15360:.1f}s   {t}')
            assert pts==times
            with sheet.open('xb') as f:
                page.save(f,format='JPEG',quality=96)
            store(proof,dict(pts=pts,sampled=samples,crop=list(box),source=game['sha256'],
                             survey=sha(survey),driver=method,sheet=sha(sheet),selected=False))
            print(proof.name,len(pts),len(samples))


if __name__=='__main__':
    with reserve('route-047-detail'):
        inspect()
