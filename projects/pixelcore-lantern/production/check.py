"""Full decode and A/V parity checks. Sample all cuts and the transitions at mobile size."""
from core import *
from fractions import Fraction
from render import caption,segment
import av,sys
T=load(H/'timeline.json')
N=T['frames']
def montage(images,name,cols,w):
    h=round(w*9/16)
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

def samplefile(name,pts):
    out={}
    with av.open(str(name)) as f:
        st=f.streams.video[0]
        st.thread_count=4
        assert (st.width,st.height,st.average_rate,st.frames)==(1920,1080,60,N),(st.width,st.height,st.average_rate,st.frames)
        for i,v in enumerate(f.decode(st)):
            assert v.pts*v.time_base==Fraction(i,60),(i,v.pts,v.time_base)
            if i in pts:
                p=np.asarray(v.planes[0]).reshape(1080,-1)[:,:1920]
                assert p.std()>5 and p.max()>64 or i<120 or i>=N-600,(name,i,p.std())
                out[i]=(v.reformat(width=480,height=270).to_image(),p[935:1005,140:1780].copy())
        assert i+1==N and len(out)==len(pts)
    return out
def main():
    assert T['frames']>=18000 and len(T['cues'])==72
    cs=T['subtitles']
    for lang in ['ko','en']:
        chunks=(O/(P.name+'.'+lang+'.srt')).read_text(encoding='utf-8').strip().split('\n\n')
        assert len(chunks)==len(cs)
        assert [a.split('\n')[-1] for a in chunks]==[r[lang] for r in cs]
    for c in T['cues']:
        ck=load(W/(c['key']+'-ok.json'))
        assert (ck['start'],ck['frames'])==(c['first'],c['stop']-c['first'])
        assert ck['captions']==[{k:v for k,v in x.items() if k!='num'} for x in cs if x['key']==c['key']]
    assert all(cs[i]['stop']==cs[i+1]['first'] for i in range(len(cs)-1))
    assert cs[0]['first']==120 and cs[-1]['stop']==N-600
    meta=load(H/'sources.json')
    assert len(files)==7 and all(sha(f)==s['sha256'] for f,s in zip(files,meta['inputs']))
    parts={p for pairs in meta['sourceCues'].values() for p in pairs}
    assert {shots[p][0] for p in parts}==set(range(1,8))
    points={30,90,N-400,N-20}
    for c in cs:
        points.update((c['first'],(c['first']+c['stop'])//2,c['stop']-1))
    result=dict(seconds=N/60,frames=N,sourceClips=7,points=len(points),subtitles=len(cs),files={},mix=load(Q/'mix.json')['measured'])
    master=aud(A/'sound.m4a')
    for variant in ['captioned','clean']:
        file=O/(P.name+'.'+variant+'.mp4')
        assert aud(file)==master
        data=samplefile(file,points)
        if variant=='captioned':
            pics=data
            for j in 'abcdefg':
                cells=[]
                for c in T['cues']:
                    if c['key'][0]==j:
                        q=[x for x in cs if x['key']==c['key']]
                        for x in q:cells.append(pics[(x['first']+x['stop'])//2][0])
                montage(cells,j+'-final.jpg',4,380)
            montage([pics[x][0] for x in [30,90,N-400,N-20]],'brand.jpg',2,390)
        else:
            diff=[]
            for c in cs:
                for i in (c['first'],(c['first']+c['stop'])//2,c['stop']-1):
                    burn=pics[i][1];clean=data[i][1]
                    diff.append(float(np.mean(np.abs(burn.astype(float)-clean))))
                    assert (burn>200).sum()>3600 and diff[-1]>6,(i,c['key'],diff[-1])
            result['minCaptionDifference']=round(min(diff),2)
        result['files'][variant]=dict(sha256=sha(file),bytes=file.stat().st_size,audioHash=master)
        print(variant,len(data),flush=True)
    save(Q/'verified.json',result)
    print('PASS',N,N/60,flush=True)
if __name__=='__main__':main()
