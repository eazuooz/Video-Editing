"""Repair local narration while retaining the archived mix on both sides of each edit."""
from beds import pcm
from common import *
from changes import LINES, RANGES
import numpy as np
import soundfile as sf

SR=48000
# Low-energy points on the actual waveform, including inter-syllable breath.
joins={'C03':[(268.78,276.20)],'C05':[(131.41,140.97)],'C08':[(432.03,440.09)],
       'C10':[(316.59,326.34)],'C11':[(503.71,510.39)],'C19':[(520.60,529.47),(545.56,549.84)],
       'G05':[(2.04,5.81)],'G15':[(143.48,162.63)]}
def active(w):
    # Compare strong speech windows, excluding breaths.
    hop=2400
    m=w[:len(w)//hop*hop].reshape(-1,hop)
    return float(np.percentile(np.sqrt(np.mean(m*m,axis=1)+1e-12),75))
def spoken(k,i,a,b,level):
    path=BASE/'voice'/f'{k}-{i}.wav'
    dry,sr=sf.read(path,dtype='float32')
    assert sr==SR and dry.ndim==1
    if k=='C10' and i==1:dry=dry[:round(SR*2.23)]  # Cut the isolated syllable after the sentence.
    voiced=np.flatnonzero(np.abs(dry)>.008*max(abs(dry)))
    dry=dry[max(0,voiced[0]-480):voiced[-1]+1440]
    speed=max(.89,len(dry)/((b-a-.095)*SR))
    assert speed<1.22,(k,i,speed)
    dry=np.frombuffer(run(['-f','f32le','-ar',SR,'-ac',1,'-i','pipe:0','-af',f'atempo={speed:.6f}','-f','f32le','-'],input=dry.tobytes(),stdout=sp.PIPE).stdout,'f').copy()
    assert len(dry)<round((b-a)*SR)
    dry*=level/active(dry)
    # Smooth only the tallest peaks; do not attenuate the line as a whole.
    cap=.63
    dry=np.sign(dry)*(np.minimum(abs(dry),cap)+.15*np.tanh(np.maximum(abs(dry)-cap,0)/.15))
    dry[:400]*=np.linspace(0,1,400);dry[-720:]*=np.linspace(1,0,720)
    print(k,i,'duration',round(len(dry)/SR,2),'gap',round(b-a-len(dry)/SR,2),'speed',round(speed,2),flush=True)
    return dry
def mix(k):
    alignment=read(STAGE/'music-fit.json')
    mix=pcm(input_file(k)).copy()
    song=pcm(alignment[k]['track'])
    checks=[]
    for group,(start,end) in enumerate(joins[k]):
        r=alignment[k+('b' if group else '')]
        assert r['corr']>.77
        l,h=round(start*SR),round(end*SR)
        previous=mix[l:h]
        level=active(previous.mean(1))
        at=(l+r['offset'])%len(song)
        bed=song[at:at+h-l]*r['level']
        assert len(previous)==len(bed)
        voice=np.zeros(len(previous),dtype='float32')
        for i,(a,b,t,en) in enumerate(LINES[k]):
            if not start-.07<=a<end:continue
            line=spoken(k,i,a,b,level)
            pos=round((a-start+min(.20,max(.03,(b-a-len(line)/SR)*.34)))*SR)
            assert pos>0 and pos+len(line)<=len(voice)
            voice[pos:pos+len(line)]=line
            checks.append(dict(start=a,end=b,dryStart=start+pos/SR,dryEnd=start+(pos+len(line))/SR,ko=t,en=en))
        assert np.max(abs(voice))>.05
        n=round(SR*.032)
        f=np.minimum(1,np.minimum(np.arange(h-l),np.arange(h-l)[::-1])/n).reshape(-1,1)
        previous[:]=previous*(1-f)+(voice[:,None]+bed)*f
        sf.write(STAGE/f'{k}-bed-{group}.flac',bed,SR,subtype='PCM_24')
    assert len(checks)==len(LINES[k])
    write(STAGE/f'{k}-speech.json',checks)
    path=STAGE/(k+'-mix.wav')
    sf.write(path,mix,SR,subtype='PCM_24')
    return path
def scripts(k):
    changed=[]
    for lang in ['ko','en']:
        before=cues(k,lang);after=[]
        for a,b,t,n in before:
            if k=='C19' and b-a<.6:
                # Keep short sentence endings together even when their old caption IDs change.
                x,_,u,i=after.pop()
                merged=(' '.join((u+' '+t).split()))
                after.append((x,b,merged,i))
                if lang=='ko':changed.append((x,b,merged))
                continue
            lo,hi=RANGES[k]
            if k=='C19' and lang=='en':lo,hi=157,159
            if lo<=n<=hi:
                if n==lo:
                    for x,y,ko,en in LINES[k][:3 if k=='C19' else None]:
                        after.append((x,y,ko if lang=='ko' else en,n))
                continue
            if k=='C19' and ((lang=='en' and n==164)or(lang=='ko' and 286<=n<=288)):
                if n in [164,286]:
                    x,y,ko,en=LINES[k][3]
                    after.append((x,y,ko if lang=='ko' else en,n))
                continue
            after.append((a,b,t,n))
        if k=='C19':
            assert min(b-a for a,b,_,_ in after)>=.6
        subfile(k,lang,after)
    return changed
if __name__=='__main__':
    for k in sys.argv[1:] or LINES:
        scripts(k);mix(k)
