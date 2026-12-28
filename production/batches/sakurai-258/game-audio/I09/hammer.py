"""One non-musical strike, different attack and reverb settings. 48 kHz, 60 fps."""
from pathlib import Path
import hashlib
import numpy as np
from scipy.signal import butter,sosfilt
import soundfile as sf

RATE=48000
SPF=800
SINGLE=(48,)
RAPID=(24,38,52,66,80)
HOLD=10
# Each tuple is (milliseconds to crest, reverb gain, early decay in seconds).
LONG=(3,.82,.029)
DRY=(3,.105,.029)
TAKES={
    '01':(156,SINGLE,((85,.82,.029),DRY)),
    '04':(150,SINGLE,((85,.105,.029),DRY)),
    '07':(150,SINGLE,(LONG,DRY)),
    '08':(168,RAPID,(LONG,DRY)),
    '11':(150,SINGLE,((3,.105,.135),DRY)),
    '13':(168,RAPID,(DRY,LONG)),
}
CUTS={sid:2*v[0] for sid,v in TAKES.items()}


def strike(ms,wet,body):
    t=np.arange(RATE*3//2)/RATE
    rng=np.random.default_rng(944553)
    def noise(lo,hi):
        sig=sosfilt(butter(2,(lo,hi),fs=RATE,btype='band',output='sos'),rng.standard_normal(len(t)))
        return sig/np.std(sig)
    # One tool strike: broadband contact and inharmonic metal resonances.
    x=.35*noise(440,5700)+.6*noise(75,260)
    for f,weight in [(271,.67),(913,.43),(1769,.24),(2864,.23),(4303,.1)]:
        x+=weight*np.sin(t*(2*np.pi*f))
    dt=t-ms*.001
    envelope=np.exp(-np.maximum(0,dt)/body)*np.minimum(1,t/(ms*.001))**2
    x*=envelope
    x/=np.max(np.abs(x))
    # Decaying diffuse tail, leaving the beginning unchanged.
    tail_time=np.maximum(0,dt-.038)
    diffuse=.2*noise(410,3690)+.27*noise(165,760)
    diffuse+=.2*np.sin(2*np.pi*911*t)+.15*np.sin(2*np.pi*269*t)
    diffuse*=(1-np.exp(-tail_time*73))*np.exp(-tail_time*3.95)
    return x+wet*diffuse


def build():
    cuts=[]
    for frames,stamps,pair in TAKES.values():
        for preset in pair:
            segment=np.zeros(frames*SPF)
            hit=strike(*preset)
            for f in stamps:
                dst=segment[f*SPF:][:len(hit)]
                dst+=hit[:len(dst)]
            segment[-2080:-480]*=np.linspace(1,0,1600)
            segment[-480:]=0  # the shared fade now acts only on silence
            cuts.append(segment)
    audio=np.concatenate(cuts)
    return np.repeat((audio*.8/np.max(np.abs(audio)))[:,None],2,axis=1)


if __name__=='__main__':
    import sys
    path=Path(sys.argv[1])
    assert path.is_absolute() and not path.exists() and path.suffix=='.wav'
    path.parent.mkdir(parents=True,exist_ok=True)
    sf.write(path,build(),RATE,subtype='PCM_24')
    print(hashlib.sha256(path.read_bytes()).hexdigest(),sf.info(path).duration)
