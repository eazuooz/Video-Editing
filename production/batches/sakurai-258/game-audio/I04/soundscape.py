"""Four listening demonstrations built from the project's own audio library."""
from pathlib import Path
import hashlib
import subprocess
import numpy as np
import soundfile as sf
from scipy.signal import sosfilt, butter

RATE = 48000
ROOT = Path(__file__).resolve().parents[5]
CUTS = {'01':(0,8), '04':(8,16), '06':(16,24), '11':(24,32)}
ASSETS = {
    'tune':('shared/assets/music/incompetech/Pixel-Peeker-Polka-faster.mp3',
            'b2609a077fae292679f25b83519f470ed308abb40d11f89bff8c6f896deefed3'),
    'coffee':('unity/LofiGamingRoomWeb/Assets/LofiRoom/Audio/morning-coffee.mp3',
              '5ffed9c4bfe3e0d7e7d480e3fe96f9d9f311a510ba9b59c8ca1377f93955dbe9'),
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


def components():
    t = np.arange(4*RATE)/RATE
    window = np.clip(np.minimum(t/.045,(4-t)/.12),0,1)[:,None]
    fire = .55*excerpt('hearth',2)
    tune = excerpt('tune',16)
    chill = excerpt('coffee',32)
    # An illustrative rush of air rising as the slope fills the screen.
    rng = np.random.default_rng(449)
    wind = sosfilt(butter(2,(133,1100),btype='band',fs=RATE,output='sos'),
                    rng.standard_normal(len(t)))
    gust = (.11+.83*np.exp(-((t-2.58)/.71)**2))[:,None] * (wind/wind.std())[:,None]
    far = sosfilt(butter(2,1200,fs=RATE,output='sos'),chill,axis=0)
    pairs = ((fire+tune,fire+chill),
             (fire+tune,fire+tune*10**(-12/20)),
             (tune*.63,tune*.63+gust),
             (chill,.46*far+fire))
    return [np.vstack((window*a,window*b)) for a,b in pairs]


def build():
    return np.vstack([.76*ab/np.max(np.abs(ab)) for ab in components()])


if __name__=='__main__':
    import sys
    path=Path(sys.argv[1])
    assert path.is_absolute() and not path.exists() and path.suffix=='.wav'
    path.parent.mkdir(parents=True,exist_ok=True)
    sf.write(path,build(),RATE,subtype='PCM_24')
    print(hashlib.sha256(path.read_bytes()).hexdigest())
