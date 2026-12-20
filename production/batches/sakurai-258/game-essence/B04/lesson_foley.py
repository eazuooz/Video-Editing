"""GE04 original Foley and rhythm study. No speech, samples or external music.

Run on the D: workstation with python -B lesson_foley.py. A rerun verifies an
existing master and never overwrites different audio. 48 kHz mono PCM16.
0–6 s: knocks at .5/.72 s, latch at 1.64 s, three footsteps at 2.4/3.1/3.8 s.
6–12 s: three groups of four quarter notes at 120 BPM. The fourth note of
the last group is a rest. A quarter-second lead aligns the first tap with
the cursor 15 video frames into the excerpt. 12–18 s: full pattern, no rest.
"""
from pathlib import Path
from math import sin, exp, pi
from random import Random
from struct import pack
from io import BytesIO
import hashlib
import wave

DEST = Path("D:/YamyamProduction/sakurai-258/GE04/room-and-beat-v1.wav")
SR = 48_000
EVENTS = (0.5, 0.72, 1.64, 2.4, 3.1, 3.8)


def make():
    mix = [0.0] * (SR*18)
    rng = Random(2404)

    def strike(offset, freq, gain, decay, grit):
        start = round(offset * SR)
        prev = 0.
        for n in range(min(round(SR*decay*8),len(mix)-start)):
            t = n / SR
            prev = .74*prev + .26*rng.uniform(-1.,1.)
            wood = sin(2*pi*freq*t) + .32*sin(2*pi*freq*2.34*t)
            attack = min(1.,t*950)
            amp = attack * gain * exp(-t/decay)
            mix[start+n] += amp*(wood+grit*prev)

    for j,t in enumerate(EVENTS[:2]):
        strike(t,308-j*17,.37,.066,1.25)
        strike(t+.032,181,.10,.102,.86)
    strike(EVENTS[2],1340,.19,.036,2.)
    strike(1.747,356,.27,.061,1.92)
    for j,t in enumerate(EVENTS[3:]):
        strike(t,105+4*j,.33-.039*j,.112,1.81)
        strike(t+.097,275,.101-.012*j,.075,2.42)
    for j in range(24):
        if j==11:
            continue
        t = 6.25+j*.5
        note = (330,494,440,660)[j%4]
        strike(t,note,.29 if j%4 else .38,.085,.16)
        strike(t,142 if j%4==0 else 242,.15,.052,.93)
    assert max(map(abs,mix))<.96
    raw = pack(f"<{len(mix)}h",*(round(x*32767) for x in mix))
    with BytesIO() as out:
        with wave.open(out,"wb") as w:
            w.setparams((1,2,SR,0,"NONE","not compressed"))
            w.writeframes(raw)
        return out.getvalue()


if __name__=="__main__":
    body = make()
    DEST.parent.mkdir(exist_ok=True,parents=True)
    if DEST.exists():
        if DEST.read_bytes()!=body:
            raise FileExistsError(DEST)
    else:
        with DEST.open("xb") as f:
            f.write(body)
    print(DEST,hashlib.sha256(body).hexdigest())
