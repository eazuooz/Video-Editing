"""Edit authorized local excerpts only. Gameplay audio is not used."""
from pathlib import Path
import hashlib
import subprocess
import numpy as np
import soundfile as sf

RATE = 48000
ROOT = Path(__file__).resolve().parents[5]
CUTS={'01':840,'05':720,'12':840}
ASSETS = {
    'tune':('shared/assets/music/incompetech/Pixel-Peeker-Polka-faster.mp3',
            'b2609a077fae292679f25b83519f470ed308abb40d11f89bff8c6f896deefed3'),
    'coffee':('unity/LofiGamingRoomWeb/Assets/LofiRoom/Audio/morning-coffee.mp3',
              '5ffed9c4bfe3e0d7e7d480e3fe96f9d9f311a510ba9b59c8ca1377f93955dbe9'),
    'warm':('shared/assets/music/incompetech/Wholesome.mp3',
            '9eadc79a1a2cb68cd63be1432ebf8f8ae3387cb9d2e85f9b8dbc74ba5a96b231')
}


def excerpt(key, start, seconds):
    relative, digest = ASSETS[key]
    path = ROOT / relative
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
    raw = subprocess.check_output([
        'ffmpeg','-v','error','-nostdin','-threads','2','-ss',str(start),'-i',str(path),
        '-t',str(seconds),'-ac','2','-ar',str(RATE),'-f','f32le','-'],creationflags=subprocess.CREATE_NO_WINDOW)
    data = np.frombuffer(raw,'<f4').reshape(-1,2).astype(float)
    assert len(data)==seconds*RATE
    data[480:2400]*=np.linspace(0,1,1920)[:,None]
    data[-7200:]*=np.linspace(1,0,7200)[:,None]
    data[:480]=0
    data[-480:]=0
    return data / np.sqrt(np.mean(data**2))


def build():
    a=excerpt('coffee',11,7)
    b=excerpt('tune',18,7)
    triple=[excerpt(k,s,4) for k,s in [('tune',18),('warm',21),('coffee',11)]]
    data=np.vstack([a,b,*triple,b,a])
    assert len(data)==sum(CUTS.values())*800
    return .73*data/np.max(abs(data))


if __name__=='__main__':
    import sys
    path=Path(sys.argv[1])
    assert path.is_absolute() and not path.exists() and path.suffix=='.wav'
    path.parent.mkdir(parents=True,exist_ok=True)
    sf.write(path,build(),RATE,subtype='PCM_24')
    print(hashlib.sha256(path.read_bytes()).hexdigest(),sf.info(path).duration)
