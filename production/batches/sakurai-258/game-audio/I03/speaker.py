"""Make short nonmusical A/B examples from a single, original impact."""
from pathlib import Path
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt

RATE = 48000
CUTS = ('01','04','06','09','12')
N = int(RATE*2.5)
ON = 38*800


def build():
    random = np.random.default_rng(450)
    time = np.arange(N)/RATE
    t = np.maximum(0,time-ON/RATE)
    hit = time>=ON/RATE
    def band(lo,hi):
        noise = sosfilt(butter(3,(lo,hi),fs=RATE,btype='band',output='sos'),random.standard_normal(N))
        return noise/np.std(noise)

    def small(w):
        return sosfilt(butter(3,320,fs=RATE,btype='highpass',output='sos'),w)

    body = .65*band(54,177)*np.exp(-t*6) + np.sin(2*np.pi*(69*t + 5*(1-np.exp(-60*t))))*np.exp(-t*10)
    trail = .023*band(350,1600)*np.exp(-t*6)
    shot = .047*band(230,1305)*np.exp(-((time-.285)/.134)**2)
    first = (body+trail)*hit+shot
    onset = (.67*band(580,2450)*np.exp(-t*42)+.21*band(2000,6400)*np.exp(-t*16))*hit
    revised = first+onset
    # An illustrative speaker cabinet with early reflections and a band limit.
    crack = (.55*band(145,610)+.32*band(1450,4200))*np.exp(-t*19)*hit
    box = sosfilt(butter(2,(320,2050),fs=RATE,btype='band',output='sos'),crack)
    for samples,scale in [(367,.51),(981,.41),(1300,.37),(2576,.28),(4431,.17)]:
        box[samples:] += scale*box[:-samples].copy()
    box += .22*band(450,1000)*np.exp(-t*10)*hit
    pairs = ((first,small(first)),(small(first),small(revised)),(first,revised),
             (revised,small(revised)),(crack,box))
    out=[]
    for left,right in pairs:
        ab=np.concatenate((left,right))
        ab*=.7/np.max(np.abs(ab))
        out.append(ab)
    return np.concatenate(out)


if __name__=='__main__':
    import sys,hashlib
    path=Path(sys.argv[1])
    assert path.is_absolute() and not path.exists() and path.suffix=='.wav'
    path.parent.mkdir(parents=True,exist_ok=True)
    sf.write(path,build(),RATE,subtype='PCM_24')
    print(hashlib.sha256(path.read_bytes()).hexdigest())
