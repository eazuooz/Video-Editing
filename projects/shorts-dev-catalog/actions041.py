"""Review full action windows against the existing time audit, keeping PTS, viewport and hashes."""
from series import *
import av
from PIL import Image,ImageDraw
v='041'
def main():
    meta=P/'trials/041-corner-screening.json'
    assert sha(meta)=='1c38b2454078f0795c14b766f521e3cdf2e07260a6e16d59a750e8bc3247a92c'
    s=read(meta)
    o=s['source'];f=D/'game'/o['id']/o['name']
    assert sha(f)==o['sha256'] and sha(f.with_name('evidence.json'))==s['metadata']
    info=Q/v/('actions-'+sha(Path(__file__))[:16]+'.json')
    if info.exists():
        ready=read(info)
        assert ready['source']==sha(f) and ready['screen']==sha(meta)
        assert all(sha(info.with_suffix('.'+k+'.jpg'))==shot['sheet']for k,shot in ready['shots'].items())
        print(info);return
    windows=[]
    for name,left in [('G1',840),('G2',840),('G3',840),('G4',0)]:
        cut=s['candidates'][name]
        survey=s['surveys'][str(cut['survey'])]
        stamp=Q/'040'/survey['file'];assert sha(stamp)==survey['sha256']
        start,end=[round(x*1000)for x in cut['rangeSeconds']]
        pts=[p for p in read(stamp)['pts']if start<=p<end]
        assert len(pts)==cut['frames'] and pts[0]==cut['startPts'] and pts[-1]==cut['lastPts']
        windows.append((start,end,left,pts))
    with reserve('corner041-select'),av.open(str(f)) as cap:
        stream=cap.streams.video[0]
        stream.thread_count=2
        assert str(stream.time_base)=='1/1000'
        shots={}
        for j,(a,b,x,pts) in enumerate(windows,1):
            cap.seek(a,stream=stream,backward=True)
            width=144;canvas=Image.new('RGB',(width*10,160*((len(pts)+9)//10)))
            draw=ImageDraw.Draw(canvas);trace=[]
            for frame in cap.decode(stream):
                if frame.pts<a:continue
                if frame.pts>=b:break
                i=len(trace)
                assert frame.pts==pts[i]
                crop=frame.to_image().crop((x,0,x+1080,1080))
                trace.append(hashlib.sha256(crop.tobytes()).hexdigest())
                l,t=width*(i%10),160*(i//10)
                canvas.paste(crop.resize((144,144),Image.Resampling.LANCZOS),(l,t))
                draw.text((l+4,t+144),str(frame.pts))
            assert len(trace)==len(pts) and max(b-a for a,b in zip(pts,pts[1:]))<=17
            out=info.with_suffix('.G'+str(j)+'.jpg')
            with out.open('xb') as fp:canvas.save(fp,quality=97)
            shots['G'+str(j)]=dict(pts=pts,viewport=[x,0,1080,1080],pixels=trace,sheet=sha(out))
        store(info,dict(shots=shots,source=sha(f),screen=sha(meta),driver=sha(Path(__file__)),timebase='1/1000'))
        print(info,sha(info))
if __name__=='__main__':main()
