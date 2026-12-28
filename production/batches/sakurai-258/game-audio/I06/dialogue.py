"""Cut two approved channel narration takes into acting-direction examples."""
from pathlib import Path
import hashlib
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

RATE=48000
SPF=800
ROOT=Path(__file__).resolve().parents[5]
WAVS=["production/batches/sakurai-258/local/sakurai-we17/6e9e5cdf4893cf92/voice/chunks/01-scene.wav","production/batches/sakurai-258/local/sakurai-ge11/34c80e745d7468d9/voice/chunks/10-scene.wav"]
SHA=['d323f095429280935ef19425caecd22cbdda6d1c77f5ad7526a2907bbd47f93d',
     'c0125ef5a3ddd196b9c3b0ebb15a91389587760440fcbdbe9228f58974466601']
POINTS={'ask':(0,6.59,7.77),'long':(0,6.59,9.77),
        'now':(1,7.843,8.314),'and':(1,7.34,8.314)}
CUTS={'01':(168,[(12,'ask'),(95,'now')]),
      '08':(240,[(12,'long'),(125,'now')]),
      '09':(240,[(12,'ask'),(125,'now')]),
      '15':(210,[(9,'and'),(123,'now')]),
      '16':(432,[(167,'now'),(227,'now')]),
      '18':(312,[(9,'ask'),(82,'now'),(153,'ask'),(266,'now')])}


def sources():
    takes=[]
    for name,code in zip(WAVS,SHA):
        p=ROOT/name
        assert hashlib.sha256(p.read_bytes()).hexdigest()==code
        a,rate=sf.read(p)
        assert rate==24000 and a.ndim==1
        takes.append(resample_poly(a,2,1))
    clips={}
    for name,(i,a,b) in POINTS.items():
        part=takes[i][round(a*RATE):round(b*RATE)].copy()
        part[:480]*=np.linspace(0,1,480)
        part[-480:]*=np.linspace(1,0,480)
        clips[name]=part
    return clips


def build():
    clips=sources()
    pieces=[]
    for length,events in CUTS.values():
        track=np.zeros(length*SPF)
        for frame,word in events:
            a=clips[word]
            track[frame*SPF:frame*SPF+len(a)]+=a
        pieces.append(track)
    full=np.concatenate(pieces)
    return .79*full/max(abs(full))


if __name__=='__main__':
    import sys
    path=Path(sys.argv[1])
    assert path.is_absolute() and not path.exists() and path.suffix=='.wav'
    path.parent.mkdir(parents=True,exist_ok=True)
    sf.write(path,build(),RATE,subtype='PCM_24')
    print(hashlib.sha256(path.read_bytes()).hexdigest(),sf.info(path).duration)
