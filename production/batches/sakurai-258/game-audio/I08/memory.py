"""Local listening exercises. No audio from the historical examples."""
from pathlib import Path
import numpy as np
import subprocess
import hashlib
import soundfile as sf
from scipy.signal import butter,sosfilt

ROOT=Path(__file__).resolve().parents[5]
RATE=48000
SPF=800
SONG='unity/LofiGamingRoomWeb/Assets/LofiRoom/Audio/morning-coffee.mp3'
DIGEST='5ffed9c4bfe3e0d7e7d480e3fe96f9d9f311a510ba9b59c8ca1377f93955dbe9'
CUTS={'01':300,'04':600,'06':600,'10':480,'12':480,'21':300}


def song():
    p=ROOT/SONG
    assert hashlib.sha256(p.read_bytes()).hexdigest()==DIGEST
    samples=subprocess.check_output([
        'ffmpeg','-nostdin','-v','error','-xerror','-ss','31.7','-i',str(p),
        '-t','5','-f','f32le','-ac','2','-ar','48000','-'],creationflags=subprocess.CREATE_NO_WINDOW)
    wave=np.frombuffer(samples,'<f4').reshape(-1,2).astype(float)
    assert len(wave)==5*RATE
    wave[:480]*=np.linspace(0,1,480)[:,None]
    wave[-4000:]*=np.linspace(1,0,4000)[:,None]
    return wave


def pop(delay):
    # Single non-pitched valve release against each motion marker.
    rng=np.random.default_rng(23311)
    t=np.arange(SPF*8)/RATE
    data=sosfilt(butter(3,(730,4100),fs=RATE,btype='band',output='sos'),rng.standard_normal(len(t)))
    data*=np.exp(-42*t)*(1-np.exp(-350*t))
    track=np.zeros((240*SPF,2))
    for i in range(8):
        begin=SPF*(i*30+delay)+480  # clear the 10 ms entrance fade, still within the marked frame
        track[begin:begin+len(data)]=data[:,None]
    return track/np.max(np.abs(track))


def build():
    songclip=song()
    low=sosfilt(butter(4,350,fs=RATE,btype='lowpass',output='sos'),songclip,axis=0)
    high=sosfilt(butter(4,350,fs=RATE,btype='highpass',output='sos'),songclip,axis=0)
    def match(x):
        return x/np.sqrt(np.mean(x**2))
    def pair(a,b):
        return np.vstack((match(a),match(b)))
    cuts=(songclip,pair(low,high),pair(low+.32*high,.32*low+high),
          pair(pop(0),pop(15)),pair(pop(15),pop(0)),songclip)
    assert [len(x) for x in cuts]==[n*SPF for n in CUTS.values()]
    return np.vstack([x*(.73/np.max(np.abs(x))) for x in cuts])


if __name__=='__main__':
    import sys
    path=Path(sys.argv[1])
    assert path.is_absolute() and not path.exists() and path.suffix=='.wav'
    path.parent.mkdir(parents=True,exist_ok=True)
    sf.write(path,build(),RATE,subtype='PCM_24')
    print(hashlib.sha256(path.read_bytes()).hexdigest(),sf.info(path).duration)
