"""Single-frequency probes and non-musical foley to explain five independent sound channels."""
from pathlib import Path
import hashlib
import numpy as np
import soundfile as sf
from scipy.signal import sosfilt, butter, resample_poly

RATE=48000
ROOT=Path(__file__).resolve().parents[5]
CUTS={'03':240,'05':360,'06':240,'07':240,'09':480,'11':240,'14':240,'17':480}
SOURCE='production/batches/sakurai-258/local/sakurai-we17/6e9e5cdf4893cf92/voice/chunks/01-scene.wav'
DIGEST='d323f095429280935ef19425caecd22cbdda6d1c77f5ad7526a2907bbd47f93d'


def voice():
    path=ROOT/SOURCE
    assert hashlib.sha256(path.read_bytes()).hexdigest()==DIGEST
    data,sr=sf.read(path)
    assert sr==24000 and data.ndim==1
    take=resample_poly(data[round(6.59*sr):round(7.77*sr)],2,1)
    take[:480]*=np.linspace(0,1,480)
    take[-480:]*=np.linspace(1,0,480)
    padded=np.zeros(NS)
    padded[12000:12000+len(take)]=take
    return padded


SPF=800
NS=96000


def pulse(freq,duty=.5):
    return (np.arange(NS)*freq%RATE<RATE*duty).astype(float)-duty


def triangle(freq):
    phase=np.arange(NS)*freq%RATE*32//RATE
    return (np.minimum(phase,31-phase)-7.5)/15


def testtone(x):
    # Isolated lab tone. Low-pass to tame the highest overtones on headphones.
    out=sosfilt(butter(4,7500,fs=RATE,output='sos'),x)
    out/=np.sqrt(np.mean(out**2))
    out[:3400]*=np.linspace(0,1,3400)
    out[-8500:]*=np.linspace(1,0,8500)
    return .10*out


def compare(raw):
    # Teaching model: step by one two-unit increment every six 48 kHz samples.
    # This is a round 8 kHz example, not an emulated CPU period.
    x=sosfilt(butter(4,3300,fs=RATE,output='sos'),raw)[::6]
    target=x/np.max(abs(x))*28+64
    level=64
    steps=[]
    for v in target:
        if level<v:level=min(126,level+2)
        else:level=max(0,level-2)
        steps.append(level)
    out=sosfilt(butter(5,3100,fs=RATE,output='sos'),np.repeat(np.array(steps,dtype=float)-64,6))
    out=sosfilt(butter(2,110,fs=RATE,output='sos',btype='highpass'),out)
    out[:12000]=0
    out[70560:]=0
    return out


def build():
    t=np.arange(2*NS)/RATE
    rng=np.random.default_rng(13977)
    noise=np.repeat(rng.choice([-1.,1.],NS//4),4)
    continuous=testtone(noise)
    burst=noise*.34*np.exp(-12*t[:NS])*np.clip(t[:NS]/.003,0,1)
    effect=np.zeros_like(t)
    begin=126*SPF
    effect[begin:]=burst[:len(t)-begin]
    tone=testtone(triangle(192))
    held=np.tile(tone[24000:36000],16)  # 48 complete periods per tile
    interrupted=held.copy()
    interrupted[begin:begin+24000]=0
    for sl,direction in [(slice(begin-480,begin),-1),(slice(begin+24000,begin+24480),1)]:
        interrupted[sl]*=np.linspace(0,1,480)[::direction]
    speech=voice()
    limited=compare(speech)
    def even(data):
        return .10*data/np.sqrt(np.mean(data**2))
    table=np.interp((np.arange(NS)*192%RATE)*64//RATE,[0,11,25,37,44,60,64],[0,.7,.3,.52,-1,-.78,0])
    swap=np.concatenate([interrupted+effect,held+effect])
    cuts=[
        (testtone(pulse(173)),testtone(pulse(346))),
        tuple(testtone(pulse(192,width)) for width in (.125,.25,.5)),
        (testtone(pulse(192)),testtone(triangle(192))),
        (continuous,burst), (swap[:2*NS],swap[2*NS:]),
        (even(speech),even(limited)),
        (testtone(pulse(192)),testtone(table)),
        (held+effect,interrupted+effect)]
    out=[]
    for n,group in zip(CUTS.values(),cuts,strict=True):
        x=np.concatenate(group)
        assert len(x)==n*SPF
        x[:480]=0
        x[-480:]=0
        if len(group[0])==2*NS:
            for j in (0,2*NS):
                x[j:j+3360]*=np.clip((np.arange(3360)-480)/2880,0,1)
                x[j+2*NS-3360:j+2*NS]*=np.clip((np.arange(3360)[::-1]-480)/2880,0,1)
        out.append(x*(min(.63/np.max(np.abs(x)),.056/np.sqrt(np.mean(x*x)))))
    return np.repeat(np.concatenate(out)[:,None],2,axis=1)


if __name__=='__main__':
    import sys
    path=Path(sys.argv[1])
    assert path.is_absolute() and not path.exists() and path.suffix=='.wav'
    path.parent.mkdir(parents=True,exist_ok=True)
    sf.write(path,build(),RATE,subtype='PCM_24')
    print(hashlib.sha256(path.read_bytes()).hexdigest(),sf.info(path).duration)
