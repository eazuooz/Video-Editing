"""Original short wooden tick and handclap. Display and sound share the same beat samples."""
from functools import lru_cache
import numpy as np
from beat081 import RATE,PER_FRAME

@lru_cache(None)
def tick():
    t=np.arange(6000,dtype=np.float64)/RATE
    env=(1-np.exp(-4100*t))*np.exp(-56*t)
    s=np.sin(2*np.pi*(924*t+3*(1-np.exp(-83*t))))+.56*np.sin(2*np.pi*1386*t)
    y=env*s
    return (y/np.max(np.abs(y))).astype(np.float32)

@lru_cache(None)
def clap():
    # Four early reflections and a quiet, rounded tail.
    rng=np.random.default_rng(8106)
    t=np.arange(7200)/RATE
    x=rng.normal(0,1,len(t))
    x=np.convolve(x,[.27,.57,.16,-.16,-.57,-.27],mode='same')
    env=sum(np.where(t>=a,np.exp(-(t-a)*b),0.)*gain for a,b,gain in [(0,205,1.),(.009,183,.72),(.017,183,.55),(.026,36,.58)])
    dry=x*env
    return (dry/np.max(np.abs(dry))).astype(np.float32)

@lru_cache(None)
def wave_peaks():
    one=np.pad(tick(),(0,RATE//2-len(tick())))
    return np.max(np.abs(one.reshape(150,160)),axis=1).tolist()

def events(cues):
    from score081 import LIVE,VIEWS,schedule
    out=[]
    for c in cues:
        i=c['id']
        if i not in LIVE:continue
        a,b=LIVE[i]
        seq=c['clockFrames']
        start=seq.index(a+1)-1
        assert start>=0 and seq[start:start+b-a+1]==list(range(a,b+1))
        for f in range(a,b+1):
            hit=(f in schedule(i)[2:] and VIEWS[i] not in (8,27) and i!=49)
            if f%30 and not hit:continue
            sample=(c['start']+start+f-a)*PER_FRAME
            out.append((sample,'clap' if hit else 'tick',i,f))
    return out
