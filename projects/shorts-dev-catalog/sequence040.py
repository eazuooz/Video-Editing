"""Bind first-to-last frame checks to the earlier full audio notes and the chosen crops."""
from series import *
from PIL import Image
import av, numpy as np, math

def go():
    base=Q/'040'
    meta=P/'trials/040-input.json'
    pin=read(meta)
    assert sha(P/'drafts/040-study.json')==pin['plan']
    assert all(sha(P/k)==v for k,v in pin['inputPins'].items())
    assert read(P/'trials/040-reference-listening.json')['survey']==sha(base/'reference-survey.json')
    file=base/pin['sourceStudy']
    assert sha(file)==pin['studySha']
    survey=read(base/'reference-survey.json')
    archive=base/('sequence-'+sha(Path(__file__))[:14])
    receipt=archive/'study.json'
    if receipt.exists():
        assert all(sha(archive/k)==v for k,v in read(receipt)['sheets'].items())
        print(receipt,sha(receipt));return
    report=dict(driver=sha(Path(__file__)),source=sha(file),framing=sha(meta),original={},shots={},sheets={})
    with reserve('sequence-040'):
        archive.mkdir()
        def save(sheet,name):
            dst=archive/(name+'.jpg')
            sheet.save(dst,quality=96)
            report['sheets'][dst.name]=sha(dst)
        for k in scope[40]['refs']:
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
        report['shots']={k:dict(frames=len(x['pts']),first=x['pts'][0],last=x['pts'][-1],sheet=x['sheet']) for k,x in read(file)['shots'].items()}
        store(receipt,report)
        print(receipt,sha(receipt))
if __name__=='__main__':go()
