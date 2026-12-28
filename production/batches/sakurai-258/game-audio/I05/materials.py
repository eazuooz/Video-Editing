"""AU05, synchronized nonmusical impacts and three material tests."""
from pathlib import Path
import hashlib
import numpy as np
from scipy.signal import butter, sosfilt
import soundfile as sf

RATE = 48000
SPF = 800
# Each scene id, frames per pass, contact frames, sound on each pass.
TAKES = [
    ('01',120,(57,),('touch','blow')),
    ('03',102,(41,),('touch','blow')),
    ('06',120,(57,),('body','blow')),
    ('08',180,(27,72,117),('wood','stone')),
    ('10',180,(27,72,117),('stone','wood')),
    ('11',150,(56,),('body','split')),
    ('12',180,(27,72,117),('wood','mixed'))]


def make_hits():
    rnd = np.random.default_rng(85013)
    t = np.arange(int(.57*RATE))/RATE
    def band(lo,hi):
        s=sosfilt(butter(2,(lo,hi),fs=RATE,btype='band',output='sos'),rnd.normal(size=len(t)))
        return s/np.std(s)
    def ring(hz,decay):
        return np.sin(2*np.pi*hz*t)*np.exp(-decay*t)
    def hit(s):
        s[:27]*=np.linspace(0,1,27)
        s[-480:]*=np.linspace(1,0,480)
        return s/np.max(np.abs(s))
    touch=hit((.56*band(270,1100)+.49*band(1100,5400))*np.exp(-61*t)
              +.51*ring(190,46))
    body=hit(np.sin(2*np.pi*(65*t+3.1*(1-np.exp(-71*t))))*np.exp(-17*t)
             +.37*band(70,275)*np.exp(-16*t))
    blow=hit(.75*body+touch+.18*band(480,1600)*np.exp(-29*t))
    wood=hit(.64*ring(406,33)+.32*ring(918,57)+.64*ring(202,26)
             +.72*band(610,3520)*np.exp(-130*t)+.61*band(148,487)*np.exp(-37*t))
    stone=.54*band(90,260)*np.exp(-25*t)+.68*ring(146,25)+.18*ring(2120,43)+.56*ring(625,53)
    for pos,level in ((0,.52),(.096,.14),(.151,.12),(.219,.08),(.256,.04)):
        stone+=level*band(965,7400)*np.exp(-np.abs(t-pos)*193)
    stone+=.125*band(1200,5200)*np.exp(-np.abs(t-.062)*15)
    fracture=.42*band(515,2800)*np.exp(-np.abs(t-.068)*25)
    for pos in (.017,.046,.083,.136,.174,.293,.353):
        fracture+=.6*band(550,6340)*np.exp(-np.abs(t-pos)*227)
    split=hit(body+.56*wood+.63*fracture)
    return dict(split=split,touch=touch,blow=blow,body=body,wood=wood,stone=hit(stone))


def build():
    bank=make_hits()
    parts=[]
    for sid,frames,stamps,kinds in TAKES:
        for name in kinds:
            buf=np.zeros(frames*SPF)
            for j,stamp in enumerate(stamps):
                kind=('wood','stone','wood')[j] if name=='mixed' else name
                start=stamp*SPF
                h=bank[kind]
                buf[start:start+len(h)]=h
            parts.append(buf)
    return .76*np.concatenate(parts)


if __name__=='__main__':
    import sys
    path=Path(sys.argv[1])
    assert path.is_absolute() and not path.exists() and path.suffix=='.wav'
    path.parent.mkdir(parents=True,exist_ok=True)
    sf.write(path,build(),RATE,subtype='PCM_24')
    print(hashlib.sha256(path.read_bytes()).hexdigest(),sf.info(path).duration)
