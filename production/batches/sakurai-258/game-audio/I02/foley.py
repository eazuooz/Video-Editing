"""Procedural, nonmusical foley. Frames at 60 Hz, 800 samples per frame."""
from pathlib import Path
import hashlib
import numpy as np
from scipy import signal
import soundfile as sf

RATE, SPF = 48000, 800
# Scene, duration in frames. One contiguous source for lesson_sound.
CUTS = [('01',150),('02',150),('03',180),('06',204),('07',150),
        ('11',150),('12',180),('13',204),('14',240),('15',240),('16',180)]
LOOPS = (13,34,55,76,97,118,139,160,181)


def build():
    rng = np.random.default_rng(32167)

    def band(t, low, high):
        sos = signal.butter(3, (low,high), fs=RATE, btype="band",output="sos")
        wave = signal.sosfilt(sos,rng.normal(size=t.size))
        return wave / np.std(wave)

    def level(wave,decay):
        wave[:36] *= np.linspace(0,1,36)
        wave[-480:] *= np.linspace(1,0,480)
        return wave/np.max(np.abs(wave)) * 10**(decay/20)

    def body(kind,variation=1):
        t = np.arange(int(RATE*.65))/RATE
        if kind=='sweep':
            return (band(t,200,850)*np.exp(-((t-.138)/.076)**2) + .36*band(t,890,5100)*np.exp(-((t-.175)/.054)**2))
        if kind=='punch':
            snap = band(t,1350,6400)*np.exp(-t*66)
            thud = np.sin(2*np.pi*(76*t+6*(1-np.exp(-t*53))))*np.exp(-t*22)
            return snap*.83+thud*1.8+band(t,140,510)*np.exp(-t*29)
        if kind=='guard':
            chime = sum(np.sin(2*np.pi*t*f)*np.exp(-t*d) for f,d in [
                (1029,11),(1724,8),(2761,16),(4039,23)])
            return chime*.45+band(t,2300,6100)*np.exp(-t*83)
        if kind=='spring':
            return band(t,470,2140)*np.exp(-t*58)+.65*np.sin(2*np.pi*t*760)*np.exp(-t*38)+.4*band(t,2100,4600)*np.exp(-t*50)
        if kind=='roll':
            return (band(t,140,950)+.30*band(t,1100,4200))*np.exp(-((t-.24)/.165)**2)
        # Contact and short scrape. Secondary hollow knock for a wooden floor.
        heel = band(t,64,240)*np.exp(-t*30*variation)
        gap = .082/variation
        toe = band(t,124,540)*np.exp(-((t-gap)/.029)**2)
        scratch = band(t,640,3600)*np.exp(-((t-gap-.03)/.049)**2)
        if kind=='plank':
            tap = sum(np.sin(2*np.pi*f*t*variation)*np.exp(-t*d)
                      for f,d in [(132,17),(273,29),(591,35),(928,47)])
            return .44*tap + .9*heel + .51*toe + .13*scratch + .4*band(t,970,3900)*np.exp(-t*98)
        if kind=='grass':
            leaves = np.zeros_like(t)
            for pos in rng.uniform(0,.13,17):
                leaves += band(t,1300,8000)*np.exp(-((t-pos)/.004)**2)*rng.uniform(.05,.46)
            return .46*heel + .3*toe + .46*scratch + leaves
        return heel+.21*scratch+.5*toe

    tracks = {sid:np.zeros(duration*SPF) for sid,duration in CUTS}
    def play(sid,frame,wave,db):
        start = frame*SPF
        assert start<len(tracks[sid])
        n=min(len(wave),len(tracks[sid])-start)
        tracks[sid][start:start+n]+=level(wave.copy(),db)[:n]

    sweep,hit,guard,soft,wood = (body(k) for k in ('sweep','punch','guard','soft','plank'))
    gears = [(time,body('spring',1.)) for time in [5,17,28,39,51,56,66,80,101,116]]
    rolls = [(f,body('roll')) for f in [5,28,43,68]]
    for sid,bg,pulse in [('01',-9,-27),('02',-22,-4),('07',-22,-4)]:
        for f,a in gears+rolls:
            play(sid,f,a,bg)
        play(sid,41,sweep,bg-1)
        play(sid,57,guard if sid=='07' else hit,pulse)
    play('03',5,soft,-8)
    play('03',29,wood,-9)
    play('03',142,sweep,-5)
    for frame in (45,147):
        play('06',frame,sweep,-11)
    play('06',159,hit,-3)
    play('11',93,sweep,-4)
    play('12',37,body('sweep'),-13)
    play('12',135,wood,-3)
    play('12',135,soft,-9)
    for i,f in enumerate(LOOPS):
        play('13',f,wood,-6)
        play('14',f,body('plank',rng.uniform(.82,1.20)),rng.uniform(-12,-4))
    for f in (15,45,75,105):
        play('15',f,wood,-6)
        play('15',f+120,body('grass'),-6)
    for f in (12,42,72,102,132):
        play('16',f,body('plank'),-9)
    play('16',48,sweep,-11)
    play('16',57,hit,-5)
    play('16',118,guard,-7)
    play('16',115,sweep,-13)
    out=np.concatenate(list(tracks.values()))
    assert np.max(abs(out))<1
    return out


if __name__=='__main__':
    # This local recording is deliberately never overwritten on a second run.
    import sys
    dest=Path(sys.argv[1])
    assert dest.is_absolute() and not dest.exists() and dest.suffix=='.wav'
    dest.parent.mkdir(parents=True,exist_ok=True)
    sf.write(dest,build(),RATE,subtype='PCM_24')
    print(hashlib.sha256(dest.read_bytes()).hexdigest(),sf.info(dest).duration)
