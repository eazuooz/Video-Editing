"""Original cues for a race. No audio is sampled from the reference or the racing game."""
import wave
import numpy as np

RATE = 48000
BEAT = RATE // 2
BAR = 4 * BEAT
CROSS = 2 * BEAT
FRAME = RATE // 60


def pluck(midi, samples, sustain=.20):
    t = np.arange(samples) / RATE
    angle = 2*np.pi * 440 * 2**((midi - 69)/12) * t
    tone = np.sin(angle) + .25*np.sin(2*angle) + .08*np.sin(3*angle)
    fade = np.minimum(1, t/.005) * np.minimum(1, t[::-1]/.018)
    return tone * fade * np.exp(-t/sustain)


def parts():
    # A complete phrase every four beats. Only the accompaniment changes.
    tune = np.zeros(BAR)
    for eighth, note, length in [(0,74,2),(2,81,1),(3,78,1),(4,76,1),(5,73,1),(6,74,2)]:
        start = eighth*BEAT//2
        tune[start:start+length*BEAT//2] = .225*pluck(note, length*BEAT//2)
    bass = .155*np.concatenate([pluck(note, BEAT, .28) for note in (38,45,40,45)])
    drums = np.zeros(BAR)
    rng = np.random.default_rng(37)
    t = np.arange(BEAT)/RATE
    env = np.minimum(1,t/.002) * np.minimum(1,t[::-1]/.005)
    kick = np.sin(2*np.pi*(62*t+2.7*(1-np.exp(-t*38)))) * np.exp(-t/.105)
    snare = (rng.uniform(-1,1,BEAT) + .35*np.sin(2*np.pi*213*t)) * np.exp(-t/.077)
    for i in range(4):
        drums[i*BEAT:(i+1)*BEAT] = (.19*kick if i%2==0 else .12*snare)*env
    return tune, bass, drums


def examples():
    tune, bass, drums = parts()
    lap = tune + bass + drums
    bridge = .18*np.concatenate([pluck(note, BEAT//2, .14) for note in (69,73,76,79)])
    chord = sum(.115*pluck(note, BAR, .7) for note in (50,66,69,74,86))
    # Each car crosses at +1 s. Only when the new theme starts varies.
    return dict(layers=np.concatenate((tune, tune+bass, lap)),
                immediate=np.concatenate((lap[:CROSS], chord)),
                nextBar=np.concatenate((lap, chord)),
                linked=np.concatenate((lap, bridge, chord)),
                extraLap=np.concatenate((lap, lap, bridge, chord)))


def verify(cuts):
    tune, bass, drums = parts()
    test = cuts['layers'].reshape(3, BAR)
    assert np.array_equal(test[0], tune)
    assert np.allclose(test[1]-test[0],bass) and np.max(abs(bass))>.1
    assert np.allclose(test[2]-test[1],drums) and np.max(abs(drums))>.1
    for v in cuts.values():
        assert np.isfinite(v).all() and np.max(abs(v))<.8 and len(v)%FRAME==0
    assert np.array_equal(cuts['immediate'][:CROSS],test[2][:CROSS])
    assert np.array_equal(cuts['nextBar'][:BAR],test[2])
    assert np.array_equal(cuts['linked'][:BAR],test[2])
    assert np.array_equal(cuts['extraLap'][:BAR],test[2])
    assert np.array_equal(cuts['extraLap'][BAR:],cuts['linked'])
    assert np.max(abs(cuts['linked'][BAR:BAR+BEAT]-test[2][:BEAT]))>.1
    for kind,start in [('immediate',CROSS),('nextBar',BAR),('linked',BAR+2*BEAT),('extraLap',2*BAR+2*BEAT)]:
        assert np.array_equal(cuts[kind][start:],cuts['immediate'][CROSS:])
        assert np.max(abs(cuts[kind][start-1:start+1]))==0


def audition():
    from series import P, Q, reserve, sha, store, read
    with reserve('race-music-037'):
        driver = sha(P/'music037.py')
        folder = Q/'037'/('music-'+driver[:16])
        folder.mkdir(exist_ok=True)
        cuts = examples()
        verify(cuts)
        tracks = {}
        for kind,samples in cuts.items():
            file = folder/(kind+'.wav')
            pcm = np.rint(samples*32767).astype('<i2').tobytes()
            if not file.exists():
                with file.open('xb') as f, wave.open(f,'wb') as w:
                    w.setparams((1,2,RATE,0,'NONE','not compressed'))
                    w.writeframes(pcm)
            with wave.open(str(file),'rb') as w:
                assert w.getparams()[:4]==(1,2,RATE,len(samples))
                assert w.readframes(len(samples))==pcm
            tracks[kind] = dict(sha=sha(file),frames=len(samples)//FRAME,peakDb=round(float(20*np.log10(np.max(abs(samples)))),2))
        facts = dict(driver=driver,rate=RATE,bpm=120,beatFrames=BEAT//FRAME,tracks=tracks,sourceMusic=False,finalMix=False)
        report = folder/'proof.json'
        if not report.exists():
            store(report,facts)
        assert read(report)==facts
        print(folder,sha(report),[v['peakDb'] for v in tracks.values()])


if __name__=='__main__':
    audition()
