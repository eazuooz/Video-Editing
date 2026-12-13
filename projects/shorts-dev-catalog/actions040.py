"""Review full action windows against the existing time audit, keeping PTS, viewport and hashes."""
from series import *
import av
from PIL import Image,ImageDraw
v='040'
def main():
    meta=P/'trials/040-jump-screening.json'
    s=read(meta)
    src=P/'trials/040-jump-study.json'
    assert sha(src)==s['study'] and sha(P/'survey040.py')==s['method']
    o=read(src)['source'];f=D/'game'/o['id']/o['name']
    assert sha(f)==o['sha256']
    info=Q/v/('actions-'+sha(Path(__file__))[:16]+'.json')
    if info.exists():
        assert read(info)['source']==sha(f)
        print(info);return
    allpts=[]
    for window in s['windows']:
        z=Q/v/window['file']
        assert sha(z)==window['sha256']
        allpts+=read(z)['pts']
    windows=[(67300,69550,280),(69550,72650,640),(158000,159900,0),(242100,244100,460)]
    with reserve('jump040-select'),av.open(str(f)) as cap:
        stream=cap.streams.video[0]
        stream.thread_count=2
        assert str(stream.time_base)=='1/1000'
        shots={}
        for j,(a,b,x) in enumerate(windows,1):
            pts=[t for t in allpts if a<=t<b]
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
