"""Check candidate windows against the actual clock and the square viewport at five or more samples per second."""
from pathlib import Path
import hashlib
import math
import av
from PIL import Image, ImageDraw
from series import Q,P,sha,read,store,reserve
from sky_survey038 import source_inputs


def window(movie,video,spec,viewport):
    left,top,size=viewport
    assert 0<=left<=1920-size and 0<=top<=1080-size and size>=984
    start=round(30000*spec['start'])
    stop=round(30000*spec['end'])
    movie.seek(start,stream=video)
    pts=[]
    samples=[]
    previous=None
    repeats=[]
    for frame in movie.decode(video):
        if frame.pts<start:continue
        if frame.pts>=stop:break
        image=frame.to_image().crop((left,top,left+size,top+size))
        digest=hashlib.sha256(image.tobytes()).digest()
        if digest==previous:repeats.append(frame.pts)
        previous=digest
        if len(pts)%5==0 or frame.pts+1001>=stop:
            samples.append((frame.pts,image.resize((198,198),Image.Resampling.LANCZOS)))
        pts.append(frame.pts)
    assert 0<=pts[0]-start<1001 and 0<stop-pts[-1]<=1001
    assert all(b-a==1001 for a,b in zip(pts,pts[1:]))
    assert samples[-1][0]==pts[-1]
    sheet=Image.new('RGB',(1200,220*math.ceil(len(samples)/6)),'#101725')
    draw=ImageDraw.Draw(sheet)
    for k,(point,image) in enumerate(samples):
        x=200*(k%6)
        y=220*(k//6)
        sheet.paste(image,(x,y))
        draw.text((x+6,y+199),f'{point/30000:.4f} s')
    return dict(candidate=spec,square=viewport,pts=pts,repeated=repeats,samples=[p for p,_ in samples]),sheet


def run():
    survey=P/'trials/038-game-survey.json'
    assert sha(survey)=='7041adc736d6241c96d43e08c5384c65a99aca2fea858e3c325c5eb75922eaa4'
    reference=read(survey)
    src,proof=source_inputs()
    assert proof['game']==reference['source']['sha256']
    root=Q/'038'
    assert sha(root/reference['survey'])==reference['sha256']
    scans=reference['candidates']
    crops=[[442,74,996],[487,87,990],[585,84,986],[473,80,992],[539,80,990]]
    tag=sha(Path(__file__))
    path=root/f'windows-{tag[:16]}.json'
    inputs=dict(survey=sha(survey),driver=tag,source=proof)
    if path.exists():
        saved=read(path)
        assert saved['inputs']==inputs and all(sha(root[r['sheet']])==r['sha256'] for r in saved['windows'])
        print(path,sha(path))
        return
    with reserve('sky-windows-038'),av.open(str(src)) as movie:
        video,=movie.streams.video
        video.thread_count=2
        assert str(video.time_base)=='1/30000' and str(video.average_rate)=='30000/1001'
        assert (video.width,video.height)==(1920,1080) and not movie.streams.audio
        records=[]
        used=set()
        for j,(spec,crop) in enumerate(zip(scans,crops,strict=True),1):
            row,image=window(movie,video,spec,crop)
            assert used.isdisjoint(row['pts'])
            used.update(row['pts'])
            out=root/f'{path.stem}-{j}.jpg'
            with out.open('xb')as dst:image.save(dst,format='JPEG',quality=95)
            records.append(dict(row,sheet=out.name,sha256=sha(out)))
            print(j,len(row['pts']),len(row['samples']),len(row['repeated']))
        store(path,dict(inputs=inputs,windows=records,selected=False,publicUseConfirmed=False))
        print(path,sha(path))


if __name__=='__main__':
    run()
