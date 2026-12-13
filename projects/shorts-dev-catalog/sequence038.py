"""Bind first-to-last frame checks to the earlier full audio notes and the chosen crops."""
from series import *
from sky_survey038 import source_inputs
from PIL import Image
import av, numpy as np, math

def go():
    file,inputs=source_inputs()
    meta=P/'trials/038-framing.json'
    assert sha(meta)=='d7fb2ef1b0665aeb35d93d5b8f7d7e3807f282e3ddc8c78698bde2146083a337'
    pin=read(meta)
    base=Q/'038'
    survey=read(base/'reference-survey.json')
    archive=base/('sequence-'+sha(Path(__file__))[:14])
    receipt=archive/'study.json'
    if receipt.exists():
        assert all(sha(archive/k)==v for k,v in read(receipt)['sheets'].items())
        print(receipt,sha(receipt));return
    report=dict(driver=sha(Path(__file__)),source=inputs['game'],framing=sha(meta),original={},shots={},sheets={})
    with reserve('sequence-038'):
        archive.mkdir()
        def save(sheet,name):
            dst=archive/(name+'.jpg')
            sheet.save(dst,quality=96)
            report['sheets'][dst.name]=sha(dst)
        for k in scope[38]['refs']:
            src=refs/source(k)['local']
            assert sha(src)==survey[k]['source'] and sha(Q/'reference/asr'/(k+'.json'))==survey[k]['transcript']
            with av.open(str(src))as movie:
                video=movie.streams.video[0];video.thread_count=2
                samples=[];deltas=[];prior=None;pts=[]
                for n,f in enumerate(movie.decode(video)):
                    if n:assert 0<f.time-pts[-1]<.12
                    pts.append(f.time)
                    rgb=f.reformat(90,160,format='rgb24').to_ndarray()
                    delta=0 if not n else float(abs(prior-rgb).mean())
                    prior=rgb.astype(np.int16)
                    deltas.append(round(delta,3))
                    if n==0 or f.time-samples[-1][0]>=.55 or (delta>=25 and f.time-samples[-1][0]>.14):
                        samples.append((f.time,Image.fromarray(rgb)))
                assert abs(pts[-1]+float(1/video.average_rate)-float(source(k)['duration']))<.21
                samples.append((f.time,Image.fromarray(rgb)))
                page=Image.new('RGB',(1080,160*math.ceil(len(samples)/12)))
                for j,(_,photo) in enumerate(samples):page.paste(photo,(90*(j%12),160*(j//12)))
                save(page,k)
                report['original'][k]=dict(sha=sha(src),count=len(pts),first=pts[0],last=pts[-1],shown=[round(t,4)for t,_ in samples],deltas=deltas)
        with av.open(str(file))as movie:
            video,=movie.streams.video;video.thread_count=2
            assert not movie.streams.audio and str(video.time_base)=='1/30000'
            for scene in pin['sourceSeconds']:
                pts=[];hashes=[];key=scene['shot']
                crop=scene['square'];x,y,w=crop
                a,z=scene['candidatePts'];movie.seek(a,stream=video)
                sheet=Image.new('RGB',(960,80*math.ceil(scene['candidateSourceFrames']/12)))
                for f in movie.decode(video):
                    if f.pts<a:continue
                    if f.pts>z:break
                    j=len(pts);pts.append(f.pts)
                    image=f.to_image().crop((x,y,x+w,y+w))
                    hashes.append(hashlib.sha256(image.tobytes()).hexdigest())
                    sheet.paste(image.resize((80,80),Image.Resampling.LANCZOS),(j%12*80,j//12*80))
                assert pts==list(range(a,z+1,1001)) and len(set(hashes))==len(pts)==scene['candidateSourceFrames']
                save(sheet,key)
                report['shots'][key]=dict(pts=pts,images=hashes,crop=crop)
        store(receipt,report)
        print(receipt,sha(receipt),[(k,z['count'],len(z['shown'])) for k,z in report['original'].items()])
if __name__=='__main__':go()
