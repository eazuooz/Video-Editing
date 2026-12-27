"""Full decode and A/V parity checks. Sample all cuts and the transitions at mobile size."""
from core import *
from fractions import Fraction
from design import caption
import av,sys
T=load(H/'timeline.json')
N=T['frames']
def montage(images,name,cols,w):
    h=round(w*16/9)
    out=Image.new('RGB',((w+3)*cols,(h+3)*math.ceil(len(images)/cols)),'#303743')
    for i,pic in enumerate(images):
        out.paste(pic.resize((w,h),Image.Resampling.LANCZOS),((i%cols)*(w+3),(i//cols)*(h+3)))
    out.save(Q/name,quality=94)
def aud(file):
    h=hashlib.sha256();end=None;count=0
    with av.open(str(file)) as c:
        s=c.streams.audio[0]
        assert s.rate==48000 and s.channels==2
        for p in c.demux(s):
            if p.pts is None:continue
            if end is not None:assert p.pts==end
            h.update(bytes(p));end=p.pts+p.duration
            for f in p.decode():
                count+=f.samples
                assert np.isfinite(f.to_ndarray()).all()
        assert abs(end*s.time_base-N/60)<.002
        assert abs(count-N*800)<=1024
        return h.hexdigest()

def main():
    edits=T['cues']
    packet=aud(A/'sound.m4a');log={}
    points=set()
    for c in edits:
        a,b=c['first'],c['stop']
        points.update((a,b-1,(a+b)//2,a+(b-a)//4,b-(b-a)//4))
    examples={};previous=None
    for tag in ('captioned','clean'):
        path=O/f'{P.name}.{tag}.mp4'
        assert aud(path)==packet
        n=0;k=0
        minlight=255
        with av.open(str(path)) as c:
            v=c.streams.video[0]
            v.thread_count=4
            assert (v.width,v.height,v.average_rate,v.codec_context.pix_fmt)==(1080,1920,60,'yuv420p')
            assert str(v.sample_aspect_ratio)=='1'
            for frame in c.decode(v):
                assert frame.pts*v.time_base==Fraction(n,60)
                if n>=edits[k]['stop']:k+=1
                plane=frame.planes[0];Y=np.frombuffer(plane,np.uint8,count=plane.line_size*1920).reshape(1920,-1)[:,:1080]
                maxlight=int(Y[412:1420:8,120:960:8].max());minlight=min(minlight,maxlight)
                assert maxlight>55,(n,'empty panel')
                if tag=='captioned':
                    assert Y[1440:1680:6,120:960:6].max()>181
                    if n in points:
                        pic=frame.to_image()
                        ref=np.asarray(caption(edits[k]['ko']).convert('L')).astype(float)
                        got=np.asarray(pic.crop((0,1440,1080,1680)).convert('L'))
                        assert np.mean(abs(ref-got))<4,(n,'wrong caption')
                        if n in [0,edits[10]['first']+4,edits[14]['first']]:pic.save(Q/f'native-{n}.jpg',quality=95)
                        examples[n]=pic.resize((375,667),Image.Resampling.LANCZOS)
                else:
                    assert Y[1445:1675:8,120:960:8].max()<60,(n,'caption on clean')
                n+=1
        assert n==N
        log[tag]=dict(frames=n,width=1080,height=1920,sha256=sha(path),audioPackets=packet,bytes=path.stat().st_size,minPanelHighlight=minlight)
        print(tag,n,'frames',path.stat().st_size,flush=True)
    for c in edits:
        a,b=c['first'],c['stop']
        im1=np.asarray(examples[a+(b-a)//4],dtype=float)
        im2=np.asarray(examples[b-(b-a)//4],dtype=float)
        assert np.max(abs(im1[140:495]-im2[140:495]))>14,(a,'static shot')
    montage([examples[(c['first']+c['stop'])//2] for c in edits],'midpoints.jpg',5,253)
    montage([examples[pt] for c in edits for pt in [c['first'],c['stop']-1]],'joins.jpg',6,170)
    montage([examples[pt] for c in edits if c['num'] in (2,8,10,11,12,14,16,17) for pt in [c['first']+(c['stop']-c['first'])//4,c['stop']-(c['stop']-c['first'])//4]],'moves.jpg',4,258)
    for k in [1,4,10,13,15]:
        c=edits[k];pic=examples[(c['first']+c['stop'])//2].copy()
        d=ImageDraw.Draw(pic);d.line((187,0,187,667),fill='#f41d62')
        d.rectangle((32,38,342,585),outline='#3ef1ac')
        pic.save(Q/f'guide-{k+1}.jpg',quality=95)
    log.update(duration=N/60,checkedSamples=len(points),sources=7,voiceRecognition=load(Q/'asr.json'),mix=load(Q/'mix.json'))
    save(Q/'result.json',log)
if __name__=='__main__':main()
