"""Edit an existing licensed channel track. No music from the game recordings."""
import hashlib
import subprocess
from pathlib import Path
import numpy as np
import soundfile as sf

RATE=48000
SPF=800
ROOT=Path(__file__).resolve().parents[5]
SONG='shared/assets/music/incompetech/Wholesome.mp3'
DIGEST='9eadc79a1a2cb68cd63be1432ebf8f8ae3387cb9d2e85f9b8dbc74ba5a96b231'
# Two equal-length passes in each example.
CUTS={'01':285,'04':270,'09':420,'16':225}


def clip(start_sec,frames,rate=1.):
    path=ROOT/SONG
    wave=subprocess.check_output([
        'ffmpeg','-nostdin','-v','error','-xerror','-threads','2','-filter_threads','2',
        '-ss',str(start_sec),'-i',str(path),'-af',f'atempo={rate},aresample=48000',
        '-t',str(frames/60),'-ac','2','-ar','48000','-f','f32le','-'],
        creationflags=subprocess.CREATE_NO_WINDOW)
    data=np.frombuffer(wave,dtype='<f4').reshape(-1,2).astype(float)
    assert len(data)==frames*SPF
    w=np.linspace(0,1,380)[:,None]
    data[:len(w)]*=w
    data[-len(w):]*=w[::-1]
    return data


def fade(a):
    result=a.copy()
    result[-4840:]*=np.linspace(1,0,4840)[:,None]
    return result


def build():
    assert hashlib.sha256((ROOT/SONG).read_bytes()).hexdigest()==DIGEST
    part=clip(0,225)
    intro=.68*clip(6.5,60)
    silent=np.zeros_like(intro)
    # The 8-beat section is 225 frames at 128 BPM, 270 at 106.7 BPM.
    opening=[np.vstack((lead,fade(part))) for lead in (intro,silent)]
    speed=[fade(clip(0,270,k)) for k in (5/6,1.)]
    first=np.vstack((intro,part))
    repeat=[np.vstack((first,fade(tail[:135*SPF]))) for tail in (first,part)]
    same=[fade(part),fade(clip(0,225,1.12))]
    out=np.vstack(opening+speed+repeat+same)
    assert len(out)==2*sum(CUTS.values())*SPF
    return out*.76/np.max(np.abs(out))


if __name__=='__main__':
    import sys
    path=Path(sys.argv[1])
    assert path.is_absolute() and not path.exists() and path.suffix=='.wav'
    path.parent.mkdir(parents=True,exist_ok=True)
    sf.write(path,build(),RATE,subtype='PCM_24')
    print(hashlib.sha256(path.read_bytes()).hexdigest(),sf.info(path).duration)
