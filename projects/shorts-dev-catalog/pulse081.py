"""Mix original contact and clock sounds at the exact first sample of each target frame."""
import numpy as np
from score081 import LIVE,schedule,VIEWS
from sound081 import events,tick,clap
from beat081 import PER_FRAME,RATE


def sync(timeline):
    signals = events(timeline['cues'])
    assert timeline['soundEvents']==[list(r) for r in signals]
    fx = np.zeros(timeline['frames']*PER_FRAME, np.float32)
    ramps = []
    for cue in timeline['cues']:
        i = cue['id']
        if i not in LIVE:
            continue
        seq = cue['clockFrames']
        a,b = LIVE[i]
        first = seq.index(a+1)-1
        assert first >= 0 and seq[first:first+b-a+1]==list(range(a,b+1))
        assert set(seq[:first]) <= {a} and set(seq[first+b-a:])=={b}
        lo = (cue['start']+first)/60
        hi = lo+(b-a)/60+.14
        # Ease the music down under the clock. Never touch the spoken track.
        ramps.append(f"min(clip((t-{lo-.18:.6f})/.18,0,1),clip(({hi+.20:.6f}-t)/.2,0,1))")
    assert len(ramps)==len(LIVE)
    for sample,kind,i,f in signals:
        cue=timeline['cues'][i-1]
        assert i==cue['id'] and sample%PER_FRAME==0
        pos=sample//PER_FRAME-cue['start']
        assert cue['clockFrames'][pos]==f
        if kind=='clap':
            assert f in schedule(i)[2:] and VIEWS[i] not in (8,27)
            sound=clap()*.127
        else:
            assert kind=='tick' and f%30==0
            sound=tick()*.062
        assert sample+len(sound)<=len(fx)
        fx[sample:sample+len(sound)]+=sound
    assert 0 < np.max(np.abs(fx)) < .16 and len({e[0] for e in signals})==len(signals)
    return fx,"volume='1-0.63*clip("+'+'.join(ramps)+",0,1)':eval=frame"
