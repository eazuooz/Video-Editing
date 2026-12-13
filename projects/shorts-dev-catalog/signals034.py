"""Validate every synthetic example in the decoded master, including its negative controls."""
import math
import numpy as np
import score034 as lab

def correlation(x,y):
    x=x.astype(np.float64)-x.mean()
    y=y.astype(np.float64)-y.mean()
    return np.sum(x*y)/math.sqrt(np.sum(x*x)*np.sum(y*y))

def metrics(parts):
    tones=[]
    ratios=[]
    for label,x in parts:
        if label in ('coming','still','going'):
            tones.append(int(np.argmax(abs(np.fft.rfft(x,48000)))))
        elif label in ('near','quiet','distant','open','screen'):
            hz=np.fft.rfftfreq(len(x),1/48000)
            energy=abs(np.fft.rfft(x))**2
            ratios.append(round(10*math.log10(energy[hz>=1800].sum()/energy[hz<500].sum()),3))
    return tones,ratios

def check_parts(i,items):
    pitches,ratios=metrics(items)
    assert [k for k,y in items]==[r['asset'] for r in lab.slots[i]['items']]
    tail=None
    if i==5:
        # A level reduction alone cannot be the teaching example of high-frequency attenuation.
        assert abs(ratios[1]-ratios[0])<.5
        ratio=math.sqrt(np.sum(items[1][1]**2)/np.sum(items[0][1]**2))
        assert .385<ratio<.415
    if i in (7,28):assert ratios[1]-ratios[0]<-10,(i,ratios)
    if i==12:assert pitches==[479,440,407]
    if i in (26,33):
        x,y=[z for _,z in items]
        assert correlation(x[:1100],y[:1100])>.99
        tail=round(10*math.log10(np.sum(x[12000:]**2)/np.sum(y[12000:]**2)),3)
        assert tail>=15,(i,tail)
    return dict(hz=pitches,highOverLowDb=ratios,tailReductionDb=tail)

def check_mix():
    import av
    from master034 import read,qa,media,sha,sf,dest,cues,Path,store,timeline
    data=read(qa/'levels.json')
    assert data['aac']==sha(media/'master.m4a')
    assert data['bed']==sha(media/'music-gaps.wav') and data['voice']==sha(media/'voice.wav')
    voice,sr=sf.read(media/'voice.wav')
    bg,br=sf.read(media/'music-gaps.wav')
    assert sr==24000 and br==48000
    master=dest/'captioned.mp4'
    assert sha(master)==read(qa/'validation.json')['files']['captioned.mp4']
    with av.open(str(master)) as movie:
        stream=movie.streams.audio[0]
        assert stream.codec_context.sample_rate==48000
        wave=np.concatenate([p.to_ndarray().mean(axis=0) for p in movie.decode(stream)])
    assert len(wave)>=timeline['frames']*800
    out=[]
    for entry in data['examples']:
        i=entry['id']
        a,z=entry['firstSample'],entry['stopSample']
        c=cues[i-1]
        assert a==(c['start']+c['speechFrames'])*800 and z-a==c['listen']*800
        assert not np.any(bg[a:z]) and not np.any(voice[a//2:z//2])
        x=lab.audio(i);y=wave[a:z]
        items=[]
        for r in lab.slots[i]['items']:
            j,k=r['start'],r['end']
            items.append((r['asset'],y[j:k]))
        result=check_parts(i,items)
        corr=float(correlation(x,y))
        assert corr>.99,(i,corr)
        assert np.max(abs(y[:8000]))<.001 and np.max(abs(y[-8000:]))<.001
        out.append(dict(id=i,correlation=round(corr,6),**result))
    assert [r['id'] for r in out]==list(lab.slots)
    report=dict(driver=sha(Path(__file__)),movie=sha(master),proof=sha(qa/'levels.json'),backgroundAbsent=True,speechAbsent=True,measurements=out)
    f=qa/'signals.json'
    if not f.exists():store(f,report)
    assert read(f)==report
    print(sha(f),out)
if __name__=='__main__':
    from series import reserve
    with reserve('signal-check-034'):check_mix()
