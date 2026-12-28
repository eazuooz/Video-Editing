"""Return to the actual cues from this series. Never include the recordings' game audio."""
from pathlib import Path
import json
import hashlib
import numpy as np
import soundfile as sf

ROOT=Path(__file__).resolve().parents[1]
RATE=48000
SPF=800
PICKS={
    'forge':('I09','hammer',462,150),
    'arrow':('I10','crystal',1080,120),
    'desk':('I11','room',2880,240),
    'noise':('I13','probes',960,120),
    'record':('I04','room',1440,480)}
EXERCISES={'01':('forge','arrow','desk'),'04':('noise','arrow'),
           '06':('record',),'08':('forge','arrow','desk'),'11':('silent','desk')}
CUTS={sid:sum((240 if tag=='silent' else PICKS[tag][-1]) for tag in seq) for sid,seq in EXERCISES.items()}


def take(name):
    ep,key,start,n=PICKS[name]
    info=json.loads((ROOT/ep/'source-review.json').read_text(encoding='utf8'))['media'][key]
    src=Path(info['file'])
    assert hashlib.sha256(src.read_bytes()).hexdigest()==info['sha256']
    data,sr=sf.read(src,start=SPF*start,frames=SPF*n)
    assert sr==RATE and data.shape==(SPF*n,2)
    if name=='noise':
        data=np.vstack([np.zeros((12000,2)),data[:-12000]])
    data[:480]=0
    data[-480:]=0
    # Short transients need higher peaks than the continuous listening examples.
    level={'noise':.29,'desk':.50,'record':.50}.get(name,.74)
    data*=level/np.max(abs(data))
    return data


def build():
    library={tag:take(tag) for tag in PICKS}
    library["silent"]=np.zeros_like(library["desk"])
    return np.vstack([library[name] for seq in EXERCISES.values() for name in seq])


if __name__=='__main__':
    import sys
    path=Path(sys.argv[1])
    assert path.is_absolute() and not path.exists() and path.suffix=='.wav'
    path.parent.mkdir(parents=True,exist_ok=True)
    sf.write(path,build(),RATE,subtype='PCM_24')
    print(hashlib.sha256(path.read_bytes()).hexdigest(),sf.info(path).duration)
