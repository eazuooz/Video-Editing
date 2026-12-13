"""Bind first-to-last frame checks to the earlier full audio notes and the chosen crops."""
from series import *
from PIL import Image
import av, numpy as np, math

def go():
    meta=P/'trials/039-framing.json'
    assert sha(meta)=='661014d30d693f6a219e0beb4ad4f93c4fb431799ae6e93990f4f4e122c93977'
    pin=read(meta)
    base=Q/'039'
    assert sha(P/'drafts/039-preflight.json')==pin['draft']
    assert all(sha(P/k)==v for k,v in pin['inputs'].items())
    observed=read(P/'trials/039-game-survey.json')
    assert sha(base/observed['survey'])==observed['sha256']
    assert all(sha(base/k)==v for k,v in observed['notice'].items())
    info=observed['source']
    folder=D/'game'/info['id']
    file=folder/info['name']
    assert sha(Q/'leads/039'/(info['id']+'.json'))==observed['metadata']
    assert sha(folder/'evidence.json')==read(base/observed['survey'])['evidence']
    assert read(folder/'evidence.json')==info and sha(file)==info['sha256']
    survey=read(base/'reference-survey.json')
    archive=base/('sequence-'+sha(Path(__file__))[:14])
    receipt=archive/'study.json'
    if receipt.exists():
        assert all(sha(archive/k)==v for k,v in read(receipt)['sheets'].items())
        print(receipt,sha(receipt));return
    report=dict(driver=sha(Path(__file__)),source=sha(file),framing=sha(meta),original={},shots={},sheets={})
    with reserve('sequence-039'):
        archive.mkdir()
        def save(sheet,name):
            dst=archive/(name+'.jpg')
            sheet.save(dst,quality=96)
            report['sheets'][dst.name]=sha(dst)
        for k in scope[39]['refs']:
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
            assert not movie.streams.audio and str(video.time_base)=='1/15360' and video.average_rate==60
            # All windows are half-open. Check the cut before the elimination banner separately.
            windows=[(1060,1416),(97,264),(592,753),(814,1040)]
            for n,(a,z) in enumerate(windows,1):
                assert a<=pin['sourceSeconds'][n-1]['frames'][0]<pin['sourceSeconds'][n-1]['frames'][1]<z
                pts=[];hashes=[];key=f'G{n}'
                crop=[420,0,1080];x,y,w=crop
                movie.seek(a*256,stream=video)
                sheet=Image.new('RGB',(960,80*math.ceil((z-a)/12)))
                for f in movie.decode(video):
                    if f.pts<a*256:continue
                    if f.pts>=z*256:break
                    j=len(pts);pts.append(f.pts)
                    image=f.to_image().crop((x,y,x+w,y+w))
                    hashes.append(hashlib.sha256(image.tobytes()).hexdigest())
                    sheet.paste(image.resize((80,80),Image.Resampling.LANCZOS),(j%12*80,j//12*80))
                assert pts==list(range(a*256,z*256,256))
                repeats=[a+i for i in range(1,len(hashes)) if hashes[i]==hashes[i-1]]
                save(sheet,key)
                report['shots'][key]=dict(pts=pts,images=hashes,crop=crop,sameAsPrevious=repeats)
        store(receipt,report)
        print(receipt,sha(receipt),[(k,z['count'],len(z['shown'])) for k,z in report['original'].items()])
if __name__=='__main__':go()
