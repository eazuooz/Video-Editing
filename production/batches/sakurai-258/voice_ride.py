"""Even out the captions of a scene, the way a hand on the fader would.

A scene is recorded in one take, and some phrases of a take come out 6-10 dB quieter than the rest. The mixer sets one
gain for each scene, so it cannot repair that. Here every caption gets a constant gain and the gain moves only in the
quiet place before the next caption. Breaths, endings and the emphasis inside a phrase stay as recorded, and small
differences between phrases stay audible. No sample is moved, cut or added.

usage: voice_ride.py <take folder>...     print what it would do, change nothing
"""
import math
import sys
from pathlib import Path

import numpy as np

FPS, BRAND = 60, 120
KEEP = 2.0                      # dB: a caption may stay about this far from the level of its scene
UP, DOWN = 10.0, 6.0            # dB: the largest corrections


def loudness(part, rate):
    """Median level of the sounding 20 ms blocks in dBFS."""
    n = round(rate*.02)
    blocks = part[:len(part)//n*n].reshape(-1, n)
    db = 10*np.log10(np.mean(blocks*blocks, axis=1)+1e-12)
    return db[db > db.max()-25]


def quiet_place(x, lo, hi, rate):
    """Centre of the quietest 40 ms between lo and hi."""
    n, w = round(rate*.005), 8
    if hi-lo < n*(w+1):
        return (lo+hi)//2
    e = np.array([np.mean(x[i:i+n]**2) for i in range(lo, hi-n, n)])
    s = np.convolve(e, np.ones(w), "valid") if len(e) > w else e
    return lo+(int(np.argmin(s))+w//2)*n


def ride(pcm, rate, clock):
    """Return the evened int16 samples and a report for every caption."""
    assert pcm.ndim == 1 and pcm.dtype == np.int16
    x, spf = pcm.astype(np.float64)/32768, rate//FPS
    env, rows = np.zeros(len(x)), []
    for scene in clock["scenes"]:
        cues = [c for c in clock["cues"] if c["scene"] == scene["id"]]
        span = [((c["startFrame"]-BRAND)*spf, (c["endFrameExclusive"]-BRAND)*spf) for c in cues]
        levels = [loudness(x[a:b], rate) for a, b in span]
        middle = float(np.median(np.concatenate(levels)))
        gains = []
        for c, (a, b), level in zip(cues, span, levels, strict=True):
            off = float(np.median(level))-middle
            gain = max(-DOWN, min(UP, KEEP*math.tanh(off/KEEP)-off))
            peak = float(np.max(np.abs(x[a:b])))
            gain = min(gain, 20*math.log10(.95/peak)) if peak > 0 else 0.
            gains.append(gain)
            rows.append(dict(cue=c["cue"], scene=scene["id"], offsetDb=round(off, 2), gainDb=round(gain, 2),
                             resultDb=round(off+gain, 2)))
        first, last = (scene["startFrame"]-BRAND)*spf, min(len(x), (scene["endFrameExclusive"]-BRAND)*spf)
        at = first
        for k, gain in enumerate(gains):
            if k+1 == len(gains):
                env[at:last] = gain
                break
            lo, hi = span[k][1]-round(.03*rate), span[k+1][0]+round(.02*rate)
            lo = min(lo, hi-round(.09*rate))
            half = round(rate*min(.08, max(.03, (hi-lo)/rate/3)))
            middle_at = max(at+half, quiet_place(x, lo, hi, rate))
            env[at:middle_at-half] = gain
            u = (np.arange(2*half)+.5)/(2*half)
            env[middle_at-half:middle_at+half] = gain+(gains[k+1]-gain)*(.5-.5*np.cos(np.pi*u))
            at = middle_at+half
    out = x*10**(env/20)
    assert np.max(np.abs(out)) < 1 and len(out) == len(pcm)
    return np.round(out*32768).clip(-32768, 32767).astype(np.int16), rows


def summary(rows):
    before, after = (np.array([r[k] for r in rows]) for k in ("offsetDb", "resultDb"))
    return (f"{len(rows)} captions. From the level of their scene: {before.min():+.1f}..{before.max():+.1f} dB before, "
            f"{after.min():+.1f}..{after.max():+.1f} dB after. Moved by more than 1 dB: {sum(abs(r['gainDb']) > 1 for r in rows)}")


if __name__ == "__main__":
    import soundfile as sf
    from inventory import load
    for folder in map(Path, sys.argv[1:]):
        clock = load(folder/"clock/clock.json")
        pcm, rate = sf.read(folder/"clock/narration.wav", dtype="int16")
        _, rows = ride(pcm, rate, clock)
        print(folder.parent.name, summary(rows))
        for r in sorted(rows, key=lambda r: -abs(r["gainDb"]))[:6]:
            print("   ", r, clock["cues"][r["cue"]-1]["ko"].replace("\n", " ")[:26])
