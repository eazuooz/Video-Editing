"""Three readings of a sound brief. No music or borrowed recordings."""
from pathlib import Path
import hashlib
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt

RATE=48000
SPF=800
CONTACT=38
LENGTH=120
TAKES={'01':('weight','edge'),'04':('edge','trim'),
       '07':('slow','trim'),'10':('trim','brush'),'12':('brush','brush')}
CUTS={sid:LENGTH*len(kinds) for sid,kinds in TAKES.items()}


def sound_bank():
    rng=np.random.default_rng(1712)
    t=np.arange(RATE)/RATE
    def noise(lo,hi):
        wave=sosfilt(butter(3,(lo,hi),btype='band',fs=RATE,output='sos'),rng.normal(size=len(t)))
        return wave/np.max(np.abs(wave))
    def soft(d):return 1-np.exp(-t/d)
    def scale(q):return q/np.max(np.abs(q))
    weight=noise(90,480)*np.exp(-11*t)+.26*np.sin(2*np.pi*(132*t+2.8*soft(.025)))*np.exp(-10*t)
    tick=noise(1500,7100)*np.exp(-100*t)
    glass=sum(a*np.sin(2*np.pi*f*t) for f,a in [(1063,.28),(2381,.16),(3100,.13),(4297,.09)])
    high=glass+.32*noise(1800,4900)
    trim=(tick+high*np.exp(-27*t))*soft(.001)
    slow=trim*np.minimum(1,t/.078)**2
    brush=trim*.51+noise(490,1540)*soft(.006)*np.exp(-28*t)
    material={'weight':weight*soft(.002),'edge':(tick+high*np.exp(-4.6*t))*soft(.001),
              'trim':trim,'slow':slow,'brush':brush}
    for key,x in material.items():
        x[-1800:]*=np.linspace(1,0,1800)
        material[key]=scale(x)
    return material


def build():
    fx=sound_bank()
    cuts=[]
    for pair in TAKES.values():
        for name in pair:
            clip=np.zeros(SPF*LENGTH)
            clip[SPF*CONTACT:SPF*CONTACT+RATE]=fx[name]
            cuts.append(clip)
    return np.repeat((.72*np.concatenate(cuts))[:,None],2,axis=1)


if __name__=='__main__':
    import sys
    path=Path(sys.argv[1])
    assert path.is_absolute() and not path.exists() and path.suffix=='.wav'
    path.parent.mkdir(parents=True,exist_ok=True)
    sf.write(path,build(),RATE,subtype='PCM_24')
    print(hashlib.sha256(path.read_bytes()).hexdigest(),sf.info(path).duration)
