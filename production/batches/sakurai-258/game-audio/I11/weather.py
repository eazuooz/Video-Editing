"""Build the same original noise beds into a quiet room and a masking test."""
from pathlib import Path
import hashlib
import subprocess
import numpy as np
import soundfile as sf
from scipy.signal import sosfilt, butter

RATE=48000
ROOT=Path(__file__).resolve().parents[5]
CUTS={'01':480,'03':720,'05':480,'07':480,'10':480,'12':480}
ASSETS={
    'hearth':('unity/LofiGamingRoomWeb/Assets/LofiRoom/Audio/fireplace.ogg',
              'dcbd3a7937f89f4f137132c7030e47fcd9abaef4ccb950ab2c4d6bcda4561c65')
}


def excerpt(key, start):
    relative, digest = ASSETS[key]
    path = ROOT / relative
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
    raw = subprocess.check_output([
        'ffmpeg','-v','error','-nostdin','-threads','2','-ss',str(start),'-i',str(path),
        '-t','4','-ac','2','-ar',str(RATE),'-f','f32le','-'],creationflags=subprocess.CREATE_NO_WINDOW)
    data = np.frombuffer(raw,'<f4').reshape(-1,2).astype(float)
    assert len(data)==4*RATE
    return data / np.sqrt(np.mean(data**2))


def stems():
    rng=np.random.default_rng(1102)
    t=np.arange(4*RATE)/RATE
    def normal(x):
        return x/np.sqrt(np.mean(x**2))
    def band(lo,hi):
        return normal(sosfilt(butter(3,(lo,hi),fs=RATE,btype='band',output='sos'),
                               rng.normal(size=(len(t),2)),axis=0))
    fire=excerpt('hearth',2)
    rain=.16*band(290,1600)+.11*band(1000,4900)
    for i in range(330):
        start=rng.integers(len(t)-2300)
        p=t[:2100]
        f=rng.uniform(610,2200)
        drop=(.43*np.sin(2*np.pi*f*p)+.64*rng.normal(size=len(p)))*np.exp(-224*p)*rng.uniform(.4,2.65)
        pan=rng.uniform(.15,.85)
        rain[start:start+len(p)]+=drop[:,None]*[pan,1-pan]
    rain=normal(sosfilt(butter(2,3700,fs=RATE,output='sos'),rain,axis=0))
    wind=normal(band(115,380)*(.72+.29*np.sin(3.7*t))[:,None])
    room=normal(.75*fire+.36*rain+.24*wind)
    switch=np.zeros_like(room)
    for when in [1,2.5]:
        p=t[:8400]
        tick=(np.sin(p*14472)+.75*np.sin(p*9747)+.5*np.sin(p*1107))*np.exp(-p*47)
        tick*=1-np.exp(-580*p)
        start=round(when*RATE)
        switch[start:start+len(p)]+=tick[:,None]*2.1
    edge=np.clip(np.minimum(t/.065,(4-t)/.12),0,1)[:,None]
    return [v*edge for v in (fire,rain,wind,room,switch)]


def build():
    fire,rain,wind,room,tick=stems()
    takes=((.32*room,room),(fire,rain,wind),(1.05*room+tick,.20*room+tick),
           (0*room,room),(.67*wind+.11*rain,.21*wind+.55*rain),
           (tick,tick+.22*room))
    result=[]
    for parts,n in zip(takes,CUTS.values(),strict=True):
        x=np.vstack(parts)
        assert len(x)==n*800
        result.append(x*(.73/np.max(abs(x))))
    return np.vstack(result)


if __name__=='__main__':
    import sys
    path=Path(sys.argv[1])
    assert path.is_absolute() and not path.exists() and path.suffix=='.wav'
    path.parent.mkdir(parents=True,exist_ok=True)
    sf.write(path,build(),RATE,subtype='PCM_24')
    print(hashlib.sha256(path.read_bytes()).hexdigest(),sf.info(path).duration)
